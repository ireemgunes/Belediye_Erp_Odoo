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

def create(m, v):
    return models.execute_kw(DB, uid, PASSWORD, m, 'create', [v])
def execute(m, method, args):
    return models.execute_kw(DB, uid, PASSWORD, m, method, args)
def search_read(m, d, f):
    return models.execute_kw(DB, uid, PASSWORD, m, 'search_read', [d], {'fields': f})
def find_one(m, d):
    r = models.execute_kw(DB, uid, PASSWORD, m, 'search', [d], {'limit': 1})
    return r[0] if r else None

yillik_id   = find_one('hr.leave.type', [['name', '=', 'Yillik Izin']])
personeller = search_read('hr.employee', [], ['id', 'name'])

basarili = 0
for p in personeller:
    isim = p['name']
    emp_id = p['id']
    mevcut = find_one('hr.leave.allocation',
        [['employee_id', '=', emp_id], ['holiday_status_id', '=', yillik_id]])
    if mevcut:
        continue
    try:
        alloc_id = create('hr.leave.allocation', {
            'name':              'Yillik Izin - ' + isim,
            'employee_id':       emp_id,
            'holiday_status_id': yillik_id,
            'number_of_days':    20,
        })
        try:
            execute('hr.leave.allocation', 'action_validate', [[alloc_id]])
        except Exception:
            pass
        basarili += 1
    except Exception:
        pass

print(f'[OK] {basarili} personel icin izin tahsisi yapildi.')
