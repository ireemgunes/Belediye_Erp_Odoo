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
models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object')

def create(model, vals):
    return models.execute_kw(DB, uid, PASSWORD, model, 'create', [vals])

def search_read(model, domain, fields, limit=100, order='id asc'):
    return models.execute_kw(DB, uid, PASSWORD, model, 'search_read',
        [domain], {'fields': fields, 'limit': limit, 'order': order})

def find_one(model, domain):
    res = models.execute_kw(DB, uid, PASSWORD, model, 'search', [domain], {'limit': 1})
    return res[0] if res else None

# ── Belediye Hesap Planı ─────────────────────────────────────────────────────
print('Belediye hesap plani kontrol ediliyor...')

belediye_hesaplar = [
    # ─── GELİR HESAPLARI ───────────────────────────────────────────────────
    {'code': '600', 'name': 'Vergi Gelirleri',                'type': 'income'},
    {'code': '600.01', 'name': 'Emlak Vergisi',               'type': 'income'},
    {'code': '600.02', 'name': 'Cevresel Temizlik Vergisi',   'type': 'income'},
    {'code': '600.03', 'name': 'Reklam ve Ilan Vergisi',      'type': 'income'},
    {'code': '601', 'name': 'Tesebbus ve Mulkiyet Gelirleri', 'type': 'income'},
    {'code': '601.01', 'name': 'Kirac Gelirler',              'type': 'income'},
    {'code': '601.02', 'name': 'Su Satisi Gelirleri',         'type': 'income'},
    {'code': '602', 'name': 'Alinan Bagis ve Yardimlar',      'type': 'income'},
    {'code': '603', 'name': 'Diger Gelirler',                 'type': 'income'},

    # ─── GİDER HESAPLARI ───────────────────────────────────────────────────
    {'code': '700', 'name': 'Personel Giderleri',             'type': 'expense'},
    {'code': '700.01', 'name': 'Memur Maas Giderleri',        'type': 'expense'},
    {'code': '700.02', 'name': 'Isci Ucret Giderleri',        'type': 'expense'},
    {'code': '700.03', 'name': 'Sosyal Guvenlik Primleri',    'type': 'expense'},
    {'code': '701', 'name': 'Mal ve Hizmet Alimlari',         'type': 'expense'},
    {'code': '701.01', 'name': 'Yakit ve Yag Alimi',          'type': 'expense'},
    {'code': '701.02', 'name': 'Kirtasiye ve Ofis Malzemeleri','type': 'expense'},
    {'code': '701.03', 'name': 'Temizlik Malzemeleri',        'type': 'expense'},
    {'code': '701.04', 'name': 'Onarim ve Bakim Giderleri',   'type': 'expense'},
    {'code': '702', 'name': 'Sermaye Giderleri',              'type': 'expense'},
    {'code': '702.01', 'name': 'Makine ve Techizat Alimi',    'type': 'expense'},
    {'code': '702.02', 'name': 'Tasit Alimi',                 'type': 'expense'},
    {'code': '702.03', 'name': 'Bina Insaat Giderleri',       'type': 'expense'},
    {'code': '703', 'name': 'Cari Transferler',               'type': 'expense'},
    {'code': '703.01', 'name': 'Sosyal Yardimlar',            'type': 'expense'},

    # ─── AKTİF HESAPLAR ────────────────────────────────────────────────────
    {'code': '100', 'name': 'Kasa Hesabi',                    'type': 'asset_cash'},
    {'code': '102', 'name': 'Banka Hesaplari',                'type': 'asset_cash'},
    {'code': '120', 'name': 'Alicilar',                       'type': 'asset_receivable'},
    {'code': '150', 'name': 'Ilk Madde ve Malzeme',           'type': 'asset_current'},
    {'code': '253', 'name': 'Tasitlar',                       'type': 'asset_non_current'},
    {'code': '254', 'name': 'Demirbaslar',                    'type': 'asset_non_current'},

    # ─── PASİF HESAPLAR ────────────────────────────────────────────────────
    {'code': '320', 'name': 'Saticilar',                      'type': 'liability_payable'},
    {'code': '360', 'name': 'Odenecek Vergiler',              'type': 'liability_current'},
    {'code': '361', 'name': 'Odenecek SGK Primleri',          'type': 'liability_current'},
    {'code': '500', 'name': 'Belediye Sermayesi',             'type': 'equity'},
    {'code': '590', 'name': 'Donem Net Karzi',                'type': 'equity'},
]

type_map = {
    'income':              'income',
    'expense':             'expense',
    'asset_cash':          'asset_cash',
    'asset_receivable':    'asset_receivable',
    'asset_current':       'asset_current',
    'asset_non_current':   'asset_non_current',
    'liability_payable':   'liability_payable',
    'liability_current':   'liability_current',
    'equity':              'equity',
}

created = 0
skipped = 0
for h in belediye_hesaplar:
    existing = find_one('account.account', [['code', '=', h['code']]])
    if existing:
        skipped += 1
        continue
    create('account.account', {
        'code': h['code'],
        'name': h['name'],
        'account_type': type_map[h['type']],
    })
    print(f'  + {h["code"]:10} {h["name"]}')
    created += 1

print(f'\nTamamlandi! {created} hesap olusturuldu, {skipped} hesap mevcuttu.')
