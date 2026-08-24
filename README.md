# 🏛️ Belediye ERP Sistemi (Municipal ERP) — Odoo 17

[![Odoo Version](https://img.shields.io/badge/Odoo-17.0-purple.svg?style=flat-square&logo=odoo)](https://www.odoo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue.svg?style=flat-square&logo=postgresql)](https://www.postgresql.org/)
[![Docker Compose](https://img.shields.io/badge/Docker_Compose-Supported-2496ED.svg?style=flat-square&logo=docker)](https://www.docker.com/)
[![Security Hardened](https://img.shields.io/badge/Security-Hardened-green.svg?style=flat-square&logo=shield)](https://github.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

Modern yerel yönetimlerin ve belediyelerin dijital dönüşüm süreçlerini tek bir çatı altında toplamak amacıyla tasarlanmış, **Odoo 17** ve **Docker** tabanlı kurumsal kaynak planlama (ERP) altyapısıdır.

Mali işlerden satınalmaya, vatandaş şikayet yönetiminden demirbaş takibine ve insan kaynaklarına kadar tüm belediyecilik modüllerini ve otomatik iş akışlarını içerir.

---

## 🌟 Öne Çıkan Özellikler ve Modüller

| Modül | Açıklama |
| :--- | :--- |
| 🎫 **Vatandaş Hizmetleri & Talep Yönetimi** | Mahalle ve konu bazlı vatandaş talep/şikayetleri, otomatik departman yönlendirmesi ve çözüm takibi. |
| 💳 **Mali İşler & Tahakkuk/Tahsilat** | Belediye hesap planı (Gelir/Gider/Bilanço), emlak/çevre vergisi ve su faturası tahakkukları. |
| 🛒 **Satınalma & Tedarikçi Yönetimi** | Mal ve hizmet alımları, ihale/teklif süreçleri ve onay mekanizmaları. |
| 🚜 **Stok & Demirbaş Yönetimi** | Hizmet araçları, iş makineleri, yakıt ve bakım sarf malzemeleri takibi. |
| 👥 **İnsan Kaynakları & İzin Yönetimi** | Personel sicil kartları, departman organizasyon şeması ve izin tahsis süreçleri. |
| 🌐 **Vatandaş Portalı** | Vatandaşların kendi tahakkuk ve faturalarını görüntüleyebileceği portal arayüzü. |

---

## 🏗️ Mimari ve Klasör Yapısı

```text
Odoo_Belediye/
├── .env.example             # Çevre değişkenleri ve gizli anahtar şablonu
├── .gitignore               # Gizli bilgileri ve yerel verileri koruma filtresi
├── docker-compose.yml       # Docker servisleri (PostgreSQL + Odoo 17 Web)
├── config/
│   └── odoo.conf            # Üretim için sertleştirilmiş Odoo konfigürasyonu
├── nginx/
│   └── odoo.conf            # SSL, HSTS, Rate Limiting ve Güvenlik Başlıkları ters vekili
├── scripts/
│   ├── backup.py            # Otomatik veritabanı yedekleme ve rotasyon scripti (Python)
│   └── backup.sh            # Linux/Bash otomatik yedekleme scripti
├── setup_odoo.py            # Temel departman ve kullanıcı kurulum scripti
├── setup_accounts.py        # Belediye hesap planı kurulum scripti
├── setup_citizen_payments.py# Vatandaş portalı ve örnek tahakkuk kurulumu
├── setup_scenarios.py       # Örnek belediye iş senaryoları ve görevler
├── setup_stok.py            # Demirbaş ve malzeme tanımları
├── setup_izin.py            # İK izin tipleri yapılandırması
├── setup_journal_entries.py # Dönem başı açılış ve muhasebe kayıtları
├── addons/                  # Özel geliştirilen belediye modülleri
└── custom_addons/           # Ek belediye eklentileri
```

---

## 🚀 Hızlı Başlangıç

### Gereksinimler
* [Docker](https://docs.docker.com/get-docker/) & [Docker Compose](https://docs.docker.com/compose/)
* [Python 3.10+](https://www.python.org/)

### 1. Depoyu Klonlayın
```bash
git clone https://github.com/KULLANICI_ADINIZ/Odoo_Belediye.git
cd Odoo_Belediye
```

### 2. Çevre Değişkenlerini Ayarlayın
`.env.example` dosyasını `.env` olarak kopyalayın ve kendi güçlü şifrelerinizi belirleyin:
```bash
cp .env.example .env
```

### 3. Sistemi Docker ile Başlatın
```bash
docker compose up -d
```

### 4. Arayüze Erişin
* **Web Arayüzü:** `http://localhost:8069`
* **Yönetici Girişi:** `.env` dosyasında belirlediğiniz admin bilgileriyle giriş yapabilirsiniz.

### 5. Otomatik Kurulum ve Senaryo Scriptleri
Veritabanı başlatıldıktan sonra belediye şablonlarını sisteme aktarmak için:
```bash
# 1. Departmanlar ve personeller
python setup_odoo.py

# 2. Belediye hesap planı
python setup_accounts.py

# 3. Vatandaş hizmetleri ve faturalama
python setup_citizen_payments.py

# 4. Stok ve demirbaşlar
python setup_stok.py

# 5. İzin yönetimi
python setup_izin.py
```

---

## 🛡️ Güvenlik ve Üretim Ortamı Sertleştirmesi (Hardening)

Bu proje kurumsal güvenlik standartlarına uygun olarak tasarlanmıştır:

1. **Gizli Bilgi İzolasyonu:** Hiçbir şifre veya API anahtarı kod tabanında düz metin olarak yer almaz. Tüm konfigürasyon `.env` üzerinden yönetilir.
2. **Brute-Force & Rate Limiting:** Nginx ters vekilinde `/web/login` ve API uç noktaları hız sınırlandırmasına (`limit_req`) tabidir.
3. **Güvenlik Başlıkları:** `HSTS`, `X-Frame-Options (SAMEORIGIN)`, `X-Content-Type-Options (nosniff)`, `CSP` ve `Referrer-Policy` aktiftir.
4. **HTTPS ve Oturum Çerezi Güvenliği:** HTTP -> HTTPS zorunlu kılınmış, `Secure`, `HttpOnly` ve `SameSite` bayrakları etkinleştirilmiştir.
5. **Dosya Yükleme Sınırı:** İstemci dosya yüklemeleri `25MB` ile sınırlandırılmıştır.
6. **Rol Tabanlı Yetkilendirme (RBAC):** Veri erişimleri Odoo'nun model seviyesindeki (`ir.model.access`) ve kayıt seviyesindeki (`ir.rule`) izin matrisleriyle korunur.

---

## 💾 Otomatik Yedekleme & Geri Yükleme

Sistem, 14 günlük saklama politikasına (retention rotation) sahip otomatik yedekleme mekanizması içerir:

```bash
# Yedek almak için:
python scripts/backup.py

# Alınan yedeği geri yüklemek için:
docker exec -i odoo_db pg_restore -U odoo -d odoo_belediye -v < ./backups/YEDEK_DOSYASI.dump
```

---

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) altında sunulmaktadır.
