İstanbul Üniversitesi Mezun Takip Sistemi

## Alumni Tracking System

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?style=flat&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat&logo=python)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat&logo=postgresql)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat&logo=docker)](https://www.docker.com/)

Bu proje, **İstanbul Üniversitesi Web Programlama** dersi kapsamında geliştirilmekte olan **Mezun Takip Sistemi** (*Alumni Tracking System*) için hazırlanmıştır.

Proje; FastAPI altyapısı, katmanlı mimarisi, Docker konteyner desteği, PostgreSQL veritabanı altyapısı ve `/api/swagger` uç noktasıyla tam donanımlı olarak tasarlanmıştır.

---

## 📌 İçindekiler
1. [Proje Hakkında](#proje-hakkında)
2. [Teknoloji Yığını](#teknoloji-yığını)
3. [Proje Dizin Yapısı](#proje-dizin-yapısı)
4. [Uç Noktalar (Endpoints)](#uç-noktalar-endpoints)
5. [Kurulum ve Çalıştırma (Docker)](#kurulum-ve-çalıştırma-docker)

---

## 1. Proje Hakkında
Mezun Takip Sistemi, üniversite mezunları ile öğrenciler arasında köprü kurmayı, kariyer takibi yapmayı ve kurumsal iletişimi güçlendirmeyi hedefler. Platform üzerinden mezunlar profesyonel profillerini güncelleyebilir, güncel öğrenciler ise ağ kurma fırsatlarından yararlanabilir.

## 2. Teknoloji Yığını
* **Backend:** Python, FastAPI, Pydantic, SQLAlchemy
* **Veritabanı:** PostgreSQL 16
* **Konteynerizasyon:** Docker & Docker Compose
* **Dokümantasyon:** Swagger UI (`/api/swagger`)

## 3. Proje Dizin Yapısı
```text
alumni/
├── app/
│   ├── __init__.py
│   └── main.py
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── README.md
└── requirements.txt
4. Uç Noktalar (Endpoints)
GET / - Sistem sağlık ve karşılama kontrolü

GET /hello - Temel selamlama rotası

GET /hello/{name} - Kişiselleştirilmiş selamlama rotası

GET /sum/{a}/{b} - İki sayının matematiksel toplamı

GET /about - Proje manifesto ve bilgi rotası

GET /api/swagger - Swagger UI Dokümantasyonu

GET /api/users - Tüm mezun/kullanıcı kayıtlarını listele

POST /api/users - Yeni kullanıcı kaydı oluştur

PUT /api/users/{id} - Kullanıcı kaydını tamamen güncelle

PATCH /api/users/{id} - Kullanıcı kaydını kısmi (partial) güncelle

DELETE /api/users/{id} - Kullanıcı kaydını sistemden sil

5. Kurulum ve Çalıştırma (Docker)
Projeyi Docker ortamında ayağa kaldırmak için ana dizindeyken şu komutu çalıştırmanız yeterlidir:

Bash
docker-compose up --build
Uygulama ayağa kalktıktan sonra tarayıcınızdan http://localhost:8000/api/swagger adresini ziyaret edebilirsiniz.

## Alumni Tracking System (MVC Architecture)

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?style=flat&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat&logo=python)](https://www.python.org/)
[![MVC Pattern](https://img.shields.io/badge/Architecture-MVC-blue?style=flat)]()
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat&logo=docker)](https://www.docker.com/)

Bu proje, **İstanbul Üniversitesi Web Programlama** dersi kapsamında geliştirilmekte olan **Mezun Takip Sistemi** (*Alumni Tracking System*) için hazırlanmıştır. 

Hafta 4 gereksinimleri doğrultusunda proje **MVC (Model-View-Controller)** mimari desenine refaktör edilmiştir. Kod tabanı modüler katmanlara ayrılmış, sürdürülebilirlik ve ölçeklenebilirlik en üst düzeye çıkarılmıştır.

---

## 📌 İçindekiler
1. [Proje Mimarisi (MVC)](#proje-mimarisi-mvc)
2. [Proje Dizin Yapısı](#proje-dizin-yapısı)
3. [Uç Noktalar (Endpoints)](#uç-noktalar-endpoints)
4. [Kurulum ve Çalıştırma (Docker)](#kurulum-ve-çalıştırma-docker)

---

## 1. Proje Mimarisi (MVC)
* **Model (`app/models.py`):** Veri şemalarını ve doğrulama kurallarını barındırır.
* **Controller (`app/controllers.py`):** İş mantığını (business logic) ve HTTP istek rotalarını yönetir.
* **Database (`app/database.py`):** Veri katmanını soyutlar ve sonraki haftalardaki ORM geçişine zemin hazırlar.

## 2. Proje Dizin Yapısı
```text
alumni/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── controllers.py
│   └── database.py
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── README.md
└── requirements.txt

## Documentation
- Check out the [Data Design Documentation](./cdd.md) for database schemas and architecture details.



## 🚀 Güncelleme Notları (Bugünkü Çalışmalar)
Bu aşamada projeye kurumsal ve güvenli bir altyapı kazandırmak için şu modüller eklendi:
- **Logger Middleware:** Gelen isteklerin süresini, metodunu, yolunu ve durum kodunu hem terminale yazar hem de `logs/error.logs` dosyasına kaydeder.
- **404 & 5xx Guardian:** Bulunamayan sayfalar (`404`) için özel tasarlanmış şık bir HTML hata sayfası döner; sunucu içi beklenmeyen hataları (`500`) güvenli bir şekilde yakalar.
- **Yerel Swagger Entegrasyonu:** Dışa bağımlılığı ortadan kaldıran güvenli ve yerel CDN tabanlı Swagger UI route'u entegre edildi.


[Marka ve Tasarım Rehberi için tıklayın](./brand.md)

## 📚 Dokümantasyon ve Rehberler
- [Marka Kimliği (Brand)](./brand.md)[cite: 10]
- [Tasarım ve Stil Rehberi (Design)](./DESIGN.MD)[cite: 10]


## Authentication & Authorization

- **Roles:** `alumni` (standard graduate user) and `admin` (system administrator with panel and management access).
- **Password Hashing:** `pbkdf2_hmac` (`sha256`) with per-user random salt (`hash_password` / `verify_password`).
- **Session & Auth Middleware:** Signed `alumni_session` cookie (`create_session_token` / `parse_session_token`) parsed in `AuthMiddleware` (`app/main.py`) onto `request.state.user`, redirecting unauthenticated browser requests to `/web/login` and returning `401` on protected `/api/*` routes.
- **Auth & Role Routes:**
  - `/web/register` & `/api/auth/register` — User registration (default role: `alumni`).
  - `/web/login`, `/web/logout`, `/api/auth/login`, `/api/auth/logout` — Login and logout flow.
  - `/web/admin` — Role-protected admin panel for managing job postings and user roles.
  - `/web/my-page` — User-specific profile and applications page.
- **Dynamic Navigation:** `templates/_navbar.html` renders menu items dynamically based on authentication state and user `role`.



## Architecture Layers & External Services

- **Request & Layer Flow:** `Controller` (`app/controllers.py`) → `Service` (`app/services/`) → `Provider` (external API / SMTP / AI clients).
  - **Controller Layer:** Handles HTTP requests, form/query parameters, authentication/role checks, and HTML/JSON responses.
  - **Service Layer:** Encapsulates business logic (user registration, password reset, mail dispatch, and external service orchestration).
  - **Provider Layer:** Isolates third-party integrations (such as Mailtrap SMTP/API and future external/AI providers) behind clean client functions.
- **External Services:**
  - **Mailing Service (Mailtrap):** Used for email testing, registration welcome/verification messages, and password reset flows.
  - **Additional External / AI Services:** Planned/extensible provider integrations (e.g., notifications/invoice or AI assistant services).