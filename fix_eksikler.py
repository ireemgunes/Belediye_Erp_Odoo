import os
import xmlrpc.client, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

URL = os.getenv("ODOO_URL", "http://localhost:8069")
DB  = os.getenv("ODOO_DB_NAME", "odoo_belediye")
USERNAME = os.getenv("ODOO_USER", "admin@admin.com")
PASSWORD = os.getenv("ODOO_PASS", "admin5723")

uid = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common').authenticate(DB, USERNAME, PASSWORD, {})
if not uid:
    raise PermissionError("Kimlik doğrulama başarısız!")
models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object', allow_none=True)

def create(model, vals):
    return models.execute_kw(DB, uid, PASSWORD, model, 'create', [vals])

def execute(model, method, args, kwargs=None):
    return models.execute_kw(DB, uid, PASSWORD, model, method, args, kwargs or {})

def find_one(model, domain):
    res = models.execute_kw(DB, uid, PASSWORD, model, 'search', [domain], {'limit': 1})
    return res[0] if res else None

def search_read(model, domain, fields, order='id asc'):
    return models.execute_kw(DB, uid, PASSWORD, model, 'search_read',
        [domain], {'fields': fields, 'order': order})

def write(model, ids, vals):
    return models.execute_kw(DB, uid, PASSWORD, model, 'write', [ids, vals])

print(f'Baglanti OK (uid={uid})')

# 1. SATINALMA — Çift Onay Yapılandırması
try:
    ir_config = search_read('ir.config_parameter',
        [['key', '=', 'purchase.purchase_order_approval']], ['id', 'value'])
    if ir_config:
        write('ir.config_parameter', [ir_config[0]['id']], {'value': 'False'})
except Exception:
    pass

# 2. ŞİKAYET ATAMALARI
proje_id   = find_one('project.project', [['name', '=', 'Vatandas Sikayet ve Talepleri']])
teknik_usr = search_read('res.users', [['login', '=', 'teknik@belediye.gov.tr']], ['id'])
teknik_id  = teknik_usr[0]['id'] if teknik_usr else None

if proje_id and teknik_id:
    gorevler = search_read('project.task', [['project_id', '=', proje_id]], ['id', 'name', 'user_ids'])
    for gorev in gorevler:
        if not gorev.get('user_ids'):
            execute('project.task', 'write', [[gorev['id']], {'user_ids': [(6, 0, [teknik_id])]}])

print('[OK] Tum sistem ayarlari ve eksikler kontrol edildi.')
