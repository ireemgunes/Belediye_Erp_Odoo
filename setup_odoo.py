import os
import xmlrpc.client
import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ─── Bağlantı Bilgileri (Çevre değişkenlerinden alınır) ──────────────────────
URL      = os.getenv("ODOO_URL", "http://localhost:8069")
DB       = os.getenv("ODOO_DB_NAME", "odoo_belediye")
USERNAME = os.getenv("ODOO_USER", "admin@admin.com")
PASSWORD = os.getenv("ODOO_PASS", "admin5723")

# ─── Bağlantı ─────────────────────────────────────────────────────────────
common = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common")
uid    = common.authenticate(DB, USERNAME, PASSWORD, {})
if not uid:
    raise PermissionError("Kimlik doğrulama başarısız! Lütfen bilgileri kontrol edin.")

models = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object")

def create(model, vals):
    return models.execute_kw(DB, uid, PASSWORD, model, 'create', [vals])

def search_id(model, domain):
    ids = models.execute_kw(DB, uid, PASSWORD, model, 'search', [domain])
    return ids[0] if ids else None

print(f"\n[OK] Baglanti basarili! (uid={uid})\n")

# ══════════════════════════════════════════════════════════════════════════════
# 1. DEPARTMANLAR
# ══════════════════════════════════════════════════════════════════════════════
print("Departmanlar olusturuluyor...")

gs_id = search_id('hr.department', [('name', '=', 'Genel Sekreterlik')])
if not gs_id:
    gs_id = create('hr.department', {'name': 'Genel Sekreterlik'})
    print(f"   + Genel Sekreterlik (id={gs_id})")

departments = [
    'Mali İşler Müdürlüğü',
    'Satınalma Müdürlüğü',
    'Teknik İşler Müdürlüğü',
    'Park ve Bahçeler Müdürlüğü',
    'İnsan Kaynakları Müdürlüğü',
]

dept_ids = {}
for name in departments:
    dept_id = search_id('hr.department', [('name', '=', name)])
    if not dept_id:
        dept_id = create('hr.department', {'name': name, 'parent_id': gs_id})
        print(f"   + {name} (id={dept_id})")
    dept_ids[name] = dept_id

# ══════════════════════════════════════════════════════════════════════════════
# 2. KULLANICILAR & PERSONELLER
# ══════════════════════════════════════════════════════════════════════════════
print("\nKullanicilar olusturuluyor...")

users = [
    {
        'name': 'Mali İşler Sorumlusu',
        'login': 'mali@belediye.gov.tr',
        'dept': 'Mali İşler Müdürlüğü',
        'groups': ['account.group_account_user', 'purchase.group_purchase_user'],
    },
    {
        'name': 'Satınalma Sorumlusu',
        'login': 'satin@belediye.gov.tr',
        'dept': 'Satınalma Müdürlüğü',
        'groups': ['purchase.group_purchase_user', 'stock.group_stock_user'],
    },
    {
        'name': 'Teknik İşler Sorumlusu',
        'login': 'teknik@belediye.gov.tr',
        'dept': 'Teknik İşler Müdürlüğü',
        'groups': ['project.group_project_user', 'helpdesk.group_helpdesk_user'],
    },
    {
        'name': 'İK Sorumlusu',
        'login': 'ik@belediye.gov.tr',
        'dept': 'İnsan Kaynakları Müdürlüğü',
        'groups': ['hr.group_hr_user'],
    },
]

created_users = []
for u in users:
    existing_user = search_id('res.users', [('login', '=', u['login'])])
    if existing_user:
        continue

    group_ids = []
    for g in u['groups']:
        mod, name = g.split('.')
        gid = search_id('res.groups', [['full_name', 'like', name]])
        if gid:
            group_ids.append(gid)

    # Güvenli geçici şifre ataması (üretimde ilk girişte sıfırlama istenir)
    initial_pwd = os.getenv(f"USER_PWD_{u['login'].split('@')[0].upper()}", "GuvenliSifre2024!")
    user_vals = {
        'name': u['name'],
        'login': u['login'],
        'password': initial_pwd,
        'groups_id': [(4, gid) for gid in group_ids],
    }
    user_id = create('res.users', user_vals)

    emp_vals = {
        'name': u['name'],
        'user_id': user_id,
        'department_id': dept_ids[u['dept']],
    }
    emp_id = create('hr.employee', emp_vals)
    created_users.append({'name': u['name'], 'login': u['login']})
    print(f"   + {u['name']} -> {u['dept']}")

# ══════════════════════════════════════════════════════════════════════════════
# 3. HELPDESK — VATANDAŞ ŞİKAYET SİSTEMİ
# ══════════════════════════════════════════════════════════════════════════════
print("\nHelpdesk / Vatandas Hizmetleri takimi kontrol ediliyor...")

team_id = search_id('helpdesk.team', [('name', '=', 'Vatandaş Hizmetleri')])
if not team_id:
    try:
        team_id = create('helpdesk.team', {
            'name': 'Vatandaş Hizmetleri',
            'description': 'Vatandaşlardan gelen şikayet ve talepler',
            'use_stages': True,
        })
        print(f"   + Helpdesk Takımı: Vatandaş Hizmetleri (id={team_id})")
    except Exception:
        pass

categories = [
    'Yol ve Kaldırım Bozukluğu',
    'Park ve Yeşil Alan Sorunu',
    'Su ve Kanalizasyon',
    'Çevre Kirliliği / Atık',
    'Gürültü Şikayeti',
    'Sokak Aydınlatması',
    'Diğer',
]

for cat in categories:
    try:
        tag_id = search_id('helpdesk.tag', [('name', '=', cat)])
        if not tag_id:
            cat_id = create('helpdesk.tag', {'name': cat})
            print(f"   + Kategori: {cat}")
    except Exception:
        pass

print("\n" + "="*55)
print("BELEDİYE ERP KURULUMU GÜNCELLENDİ")
print("="*55)
