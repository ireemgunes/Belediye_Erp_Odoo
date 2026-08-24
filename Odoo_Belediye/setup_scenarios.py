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

def find_one(model, domain):
    res = models.execute_kw(DB, uid, PASSWORD, model, 'search', [domain], {'limit': 1})
    return res[0] if res else None

# ════════════════════════════════════════════════════════════════════════════
# 1. VATANDAŞ ŞİKAYETLERİ (Proje Görevleri)
# ════════════════════════════════════════════════════════════════════════════
print('[1] Vatandas talep ve gorevleri kontrol ediliyor...')

proje_id = find_one('project.project', [['name', '=', 'Vatandas Sikayet ve Talepleri']])
if not proje_id:
    proje_id = create('project.project', {'name': 'Vatandas Sikayet ve Talepleri'})

asama_yeni    = find_one('project.task.type', [['name', '=', 'Yeni']])
tag_park      = find_one('project.tags', [['name', '=', 'Park ve Yesil Alan']])

sikayetler = [
    {
        'name': 'Park oyun alani ekipmanlari bakimi',
        'desc': 'Cocuk oyun parkindaki salincak ve kaydiraklarin periyodik bakimi.',
        'stage': asama_yeni, 'priority': '1', 'tag': tag_park,
    },
]

for s in sikayetler:
    existing_t = find_one('project.task', [['name', '=', s['name']], ['project_id', '=', proje_id]])
    if not existing_t:
        task_id = create('project.task', {
            'name':        s['name'],
            'description': s['desc'],
            'project_id':  proje_id,
            'stage_id':    s['stage'],
            'priority':    s['priority'],
            'tag_ids':     [(4, s['tag'])] if s['tag'] else [],
        })
        print(f'   + Gorev olusturuldu (id={task_id}): {s["name"]}')

# ════════════════════════════════════════════════════════════════════════════
# 2. SATINALMA SİPARİŞLERİ
# ════════════════════════════════════════════════════════════════════════════
print('\n[2] Satinalma tedarikci ve urunleri kontrol ediliyor...')

tedarikciler = [
    {'name': 'Ornek Insaat Malzemeleri Ltd.',   'email': 'info@ornekinsaat.example.com'},
    {'name': 'Guven Temizlik Hizmetleri A.S.',  'email': 'info@guventemizlik.example.com'},
]
tid = {}
for t in tedarikciler:
    pid = find_one('res.partner', [['name', '=', t['name']]])
    if not pid:
        pid = create('res.partner', {
            'name': t['name'], 'email': t['email'],
            'is_company': True, 'supplier_rank': 1,
        })
    tid[t['name']] = pid

print('[OK] Senaryolar ve ornek veriler hazirlandi.')
