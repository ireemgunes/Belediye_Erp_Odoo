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

def find_one(model, domain):
    res = models.execute_kw(DB, uid, PASSWORD, model, 'search', [domain], {'limit': 1})
    return res[0] if res else None

def search_read(model, domain, fields):
    return models.execute_kw(DB, uid, PASSWORD, model, 'search_read',
        [domain], {'fields': fields})

def acct(code):
    return find_one('account.account', [['code', '=', code]])

journals = search_read('account.journal', [], ['id', 'name', 'type'])
bank_journal  = next((j['id'] for j in journals if j['type'] == 'bank'),  None)
misc_journal  = next((j['id'] for j in journals if j['type'] == 'general'), None)

print('Muhasebe acilis kayitlari kontrol ediliyor...')

existing_entry = find_one('account.move', [['ref', '=', 'Donem Basi Acilis Kaydi']])
if not existing_entry and misc_journal and acct('102') and acct('500'):
    move_id = create('account.move', {
        'move_type': 'entry',
        'date': '2024-01-01',
        'ref': 'Donem Basi Acilis Kaydi',
        'journal_id': misc_journal,
        'line_ids': [
            (0, 0, {
                'account_id': acct('102'),
                'name': 'Acilis - Banka Bakiyesi',
                'debit': 5000000.0,
                'credit': 0.0,
            }),
            (0, 0, {
                'account_id': acct('500'),
                'name': 'Acilis - Belediye Sermayesi',
                'debit': 0.0,
                'credit': 5000000.0,
            }),
        ]
    })
    print(f'   + Acilis kaydi olusturuldu (id={move_id})')

print('[OK] Muhasebe kayitlari tamamlandi.')
