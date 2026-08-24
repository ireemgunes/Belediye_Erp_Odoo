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

print('Stok ve demirbaslar kontrol ediliyor...')

uom_all   = search_read('uom.uom', [], ['id', 'name'])
uom_adet  = next((u['id'] for u in uom_all if 'Unit' in u['name']), uom_all[0]['id'])
uom_litre = next((u['id'] for u in uom_all if u['name'] == 'L' or 'litre' in u['name'].lower()), uom_adet)
uom_kg    = next((u['id'] for u in uom_all if u['name'].lower() == 'kg'), uom_adet)

demirbaslar = [
    {'name': 'Hizmet Araci (Kamyonet)',  'uom': uom_adet,  'maliyet': 850000},
    {'name': 'Cop Toplama Araci',        'uom': uom_adet,  'maliyet': 1200000},
    {'name': 'Greyder Is Makinesi',      'uom': uom_adet,  'maliyet': 2500000},
    {'name': 'Cim Bicme Makinesi',       'uom': uom_adet,  'maliyet': 45000},
    {'name': 'Sulama Hortumu 50m',       'uom': uom_adet,  'maliyet': 850},
    {'name': 'Dizel Yakit',             'uom': uom_litre, 'maliyet': 38},
    {'name': 'Motor Yagi',              'uom': uom_litre, 'maliyet': 120},
    {'name': 'Temizlik Bezi',           'uom': uom_kg,    'maliyet': 45},
    {'name': 'A4 Kagit Top',            'uom': uom_adet,  'maliyet': 180},
    {'name': 'Toner Kartusu',           'uom': uom_adet,  'maliyet': 650},
]

olusturulan = 0
for u in demirbaslar:
    mevcut = find_one('product.product', [['name', '=', u['name']]])
    if mevcut:
        continue
    try:
        create('product.template', {
            'name':           u['name'],
            'type':           'product',
            'standard_price': u['maliyet'],
            'uom_id':         u['uom'],
            'uom_po_id':      u['uom'],
            'purchase_ok':    True,
            'sale_ok':        False,
        })
        olusturulan += 1
    except Exception:
        pass

print(f'[OK] Demirbas tanimlari tamamlandi ({olusturulan} yeni urun).')
