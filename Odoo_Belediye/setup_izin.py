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

def search_read(model, domain, fields):
    return models.execute_kw(DB, uid, PASSWORD, model, 'search_read',
        [domain], {'fields': fields})

def write(model, ids, vals):
    return models.execute_kw(DB, uid, PASSWORD, model, 'write', [ids, vals])

print(f'Baglanti OK (uid={uid})')
print('IK izin tipleri kontrol ediliyor...')

izin_tipleri = [
    {'name': 'Yillik Izin',   'leave_val': 'no_validation', 'alloc_val': 'no', 'color': 10},
    {'name': 'Mazeret Izni',  'leave_val': 'no_validation', 'alloc_val': 'no', 'color':  4},
    {'name': 'Hastalik Izni', 'leave_val': 'no_validation', 'alloc_val': 'no', 'color':  1},
    {'name': 'Ucretsiz Izin', 'leave_val': 'hr',            'alloc_val': 'officer', 'color': 2},
    {'name': 'Dogum Izni',    'leave_val': 'no_validation', 'alloc_val': 'no', 'color':  3},
]

tip_ids = {}
for tip in izin_tipleri:
    mevcut = find_one('hr.leave.type', [['name', '=', tip['name']]])
    if mevcut:
        write('hr.leave.type', [mevcut], {
            'leave_validation_type':      tip['leave_val'],
            'allocation_validation_type': tip['alloc_val'],
        })
        tip_ids[tip['name']] = mevcut
    else:
        tid = create('hr.leave.type', {
            'name':                       tip['name'],
            'request_unit':               'day',
            'leave_validation_type':      tip['leave_val'],
            'allocation_validation_type': tip['alloc_val'],
            'time_type':                  'leave',
            'color':                      tip['color'],
        })
        tip_ids[tip['name']] = tid
        print(f'   + {tip["name"]} (id={tid})')

print('[OK] Izin tipleri guncellendi.')
