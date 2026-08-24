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

def execute(model, method, args, kwargs=None):
    return models.execute_kw(DB, uid, PASSWORD, model, method, args, kwargs or {})

# ════════════════════════════════════════════════════════════════════════════
# 1. BELEDİYE HİZMET ÜRÜNLERİ
# ════════════════════════════════════════════════════════════════════════════
print('[1] Belediye hizmet urunleri kontrol ediliyor...')

uom_all = execute('uom.uom', 'search_read', [[]], {'fields': ['id','name']})
uom_adet = next((u['id'] for u in uom_all if 'Unit' in u['name'] or 'Adet' in u['name']), uom_all[0]['id'])

gelir_hesap = find_one('account.account', [['code', '=', '600']])
if not gelir_hesap:
    gelir_hesap = find_one('account.account', [['account_type', '=', 'income']])

hizmetler = [
    {'name': 'Su Faturasi',          'description': 'Aylik su tuketim bedeli',             'fiyat': 350.0},
    {'name': 'Emlak Vergisi',        'description': 'Yillik emlak vergisi tahakkuku',       'fiyat': 1200.0},
    {'name': 'Cevre Temizlik Vergisi','description': 'Yillik cevre temizlik vergisi (CTV)', 'fiyat': 480.0},
    {'name': 'Ilan ve Reklam Vergisi','description': 'Yillik isyeri reklam ve ilan vergisi', 'fiyat': 750.0},
    {'name': 'Nikah Ucret Hizmeti',  'description': 'Belediye nikah salonu hizmet bedeli', 'fiyat': 2500.0},
    {'name': 'Park Yeri Aboneligi',  'description': 'Aylik belediye otoparkı abonelik',    'fiyat': 600.0},
]

urun_ids = {}
for h in hizmetler:
    existing = find_one('product.template', [['name', '=', h['name']]])
    if existing:
        prod = execute('product.product', 'search_read', [[['product_tmpl_id', '=', existing]]], {'fields': ['id'], 'limit': 1})
        pid = prod[0]['id'] if prod else existing
        urun_ids[h['name']] = {'id': pid, 'fiyat': h['fiyat']}
        continue

    vals = {
        'name': h['name'],
        'description_sale': h['description'],
        'type': 'service',
        'list_price': h['fiyat'],
        'standard_price': 0.0,
        'uom_id': uom_adet,
        'uom_po_id': uom_adet,
        'purchase_ok': False,
        'sale_ok': True,
    }
    if gelir_hesap:
        vals['property_account_income_id'] = gelir_hesap
    tmpl_id = create('product.template', vals)
    prod_records = execute('product.product', 'search_read',
        [[['product_tmpl_id', '=', tmpl_id]]], {'fields': ['id'], 'limit': 1})
    pid = prod_records[0]['id'] if prod_records else tmpl_id
    urun_ids[h['name']] = {'id': pid, 'fiyat': h['fiyat']}
    print(f'   + {h["name"]:35} {h["fiyat"]:>8,.0f} TL')

# ════════════════════════════════════════════════════════════════════════════
# 2. VATANDAŞLAR (Portal Kullanıcıları)
# ════════════════════════════════════════════════════════════════════════════
print('\n[2] Vatandaslar kontrol ediliyor...')

portal_group = find_one('res.groups', [['full_name', 'ilike', 'Portal']])

vatandaslar = [
    {'name': 'Kemal Aytekin',    'email': 'kemal.aytekin@example.com',    'phone': '0532 111 2201', 'adres': 'Cumhuriyet Mah. Ataturk Cad. No:12',   'mahalle': 'Cumhuriyet'},
    {'name': 'Hatice Yilmaz',    'email': 'hatice.yilmaz@example.com',  'phone': '0533 222 3302', 'adres': 'Camlica Mah. Lale Sok. No:5',           'mahalle': 'Camlica'},
    {'name': 'Ibrahim Kurt',     'email': 'ibrahim.kurt@example.com',      'phone': '0534 333 4403', 'adres': 'Yeni Mah. Istiklal Cad. No:88',         'mahalle': 'Yeni'},
    {'name': 'Gulsen Cetin',     'email': 'gulsen.cetin@example.com',      'phone': '0535 444 5504', 'adres': 'Merkez Mah. Cumhuriyet Sok. No:3',      'mahalle': 'Merkez'},
    {'name': 'Ramazan Sahin',    'email': 'ramazan.sahin@example.com',   'phone': '0536 555 6605', 'adres': 'Fatih Mah. Gul Sok. No:21',             'mahalle': 'Fatih'},
]

vatandas_ids = {}
for v in vatandaslar:
    existing_p = find_one('res.partner', [['email', '=', v['email']]])
    if existing_p:
        vatandas_ids[v['name']] = existing_p
        continue

    partner_id = create('res.partner', {
        'name':          v['name'],
        'email':         v['email'],
        'phone':         v['phone'],
        'street':        v['adres'],
        'country_id':    find_one('res.country', [['code', '=', 'TR']]),
        'customer_rank': 1,
        'comment':       f'Mahalle: {v["mahalle"]}',
    })
    vatandas_ids[v['name']] = partner_id
    print(f'   + {v["name"]:20} | {v["adres"][:40]}')

    if portal_group:
        try:
            initial_user_pwd = os.getenv("PORTAL_USER_DEFAULT_PWD", "VatandasPortal2024!")
            create('res.users', {
                'name':       v['name'],
                'login':      v['email'],
                'password':   initial_user_pwd,
                'partner_id': partner_id,
                'groups_id':  [(6, 0, [portal_group])],
            })
        except Exception:
            pass

print('\n[OK] Vatandas odeme ve portal tanimlari guncellendi.')
