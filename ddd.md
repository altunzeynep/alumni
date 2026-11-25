# Alumni Tracking System - Data Design (CDD)

## Database Schema
- **Users / Graduates Table**: Stores graduate profile information.
  - `id` (Integer, Primary Key)
  - `full_name` (String)
  - `email` (String, Unique)
  - `graduation_year` (Integer)

  ### `job_postings` (İş İlanları) Tablosu

Mezunların birbirleriyle iş imkanlarını paylaşabilmesi ve kariyer ağını genişletebilmesi için tasarlanan tablo yapısı:

| Sütun Adı | Veri Tipi | Kısıtlamalar / Özellikler | Açıklama |
| :--- | :--- | :--- | :--- |
| `id` | Integer | Primary Key, Auto Increment | İlanın benzersiz kimlik numarası |
| `title` | String(150) | Not Null | İş pozisyonunun unvanı (Örn: Backend Developer) |
| `company` | String(100) | Not Null | İlanı veren şirketin adı |
| `description` | Text | Not Null | İş tanımı, aranan nitelikler ve şartlar |
| `location` | String(100) | Nullable | Çalışma yeri / Lokasyon (Örn: İstanbul / Uzaktan) |
| `contact_email` | String(150) | Not Null | Başvuru için iletişim e-posta adresi |
| `created_at` | DateTime | Default (Current Timestamp) | İlanın sisteme eklendiği tarih ve saat |

#### İlişkiler ve Domain Kuralları:
* Her ilan bir sisteme kaydedilir ve tüm mezunlar tarafından görüntülenebilir.
* İlanlar üzerinden mezunlar arası kariyer desteği ve yönlendirme sağlanması hedeflenir.

### JobPosting Rules
- **title**: Zorunlu (required) ve maksimum 120 karakter olmalı.
- **company**: Zorunlu (required).
- **city**: Opsiyonel.
- **description**: Opsiyonel.


# Domain-Driven Design (DDD) — Users & Roles

## Kullanıcı Varlığı (User / Graduate)
- **Kimlik & İletişim:** `id`, `full_name`, `contact_email`
- **Kimlik Doğrulama:** `password_hash` (güvenli hashlenmiş parola)
- **Rol (`role`):** Sistemdeki yetki seviyesini belirler (`"alumni"` | `"admin"`).

## Roller ve Yetkiler
1. **`alumni` (Standart Mezun Kullanıcı)**
   - İş ilanlarını, duyuruları ve mezun listesini görüntüleyebilir.
   - Kendi profil/kullanıcıya özel sayfasına erişebilir.
   - İş ilanlarına başvuru oluşturabilir.
2. **`admin` (Sistem Yöneticisi)**
   - `alumni` yetkilerine ek olarak **Admin Paneli**ne erişebilir.
   - İş ilanları, duyurular ve kullanıcı kayıtları üzerinde tam yönetim/manipülasyon yetkisine sahiptir.

## Auth Akışı (Client ↔ Server)
1. Kullanıcı kayıt olur (`Register`) veya giriş yapar (`Login`).
2. Sunucu kimlik bilgilerini doğrular ve oturum/token bilgisini üretir (cookie veya header/token akışı).
3. Sonraki isteklerde kimlik/rol bilgisi doğrulanarak yetkili sayfalara ve işlemlere izin verilir.