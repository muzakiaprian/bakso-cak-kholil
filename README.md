# Bakso Cak Kholil

Aplikasi web manajemen dan kasir Bakso Cak Kholil berbasis Flask.

## Fitur
- Login dan autentikasi pengguna.
- Hak akses Admin dan Kasir (RBAC).
- Dashboard.
- Manajemen menu (CRUD).
- Manajemen transaksi.
- Pengurangan stok otomatis.
- Laporan penjualan.
- REST API menu dan transaksi.
- Database menggunakan SQLAlchemy.

## Teknologi
- Python
- Flask
- Flask SQLAlchemy
- SQLite / MySQL
- HTML, CSS, JavaScript
- Tabler UI
- REST API

## Instalasi

1. Clone repository:
   git clone URL_REPOSITORY

2. Masuk ke folder proyek:
   cd bakso-cak-kholil

3. Buat virtual environment:
   python -m venv venv

4. Aktifkan virtual environment:
   Windows PowerShell:
   .\venv\Scripts\Activate.ps1

5. Install dependensi:
   python -m pip install -r requirements.txt

6. Salin .env.example menjadi .env dan sesuaikan konfigurasi.

7. Jalankan aplikasi:
   python app.py

8. Buka browser:
   http://127.0.0.1:5000

## Akun Pengguna

Akun admin dibuat menggunakan:
   python buat_admin.py

Akun kasir dapat dibuat melalui pengelolaan database.

## REST API

### Menu
- GET /api/menu
- GET /api/menu/<id>

### Transaksi
- GET /api/transaksi
- GET /api/transaksi/<id>
- POST /api/transaksi

Endpoint API memerlukan autentikasi.

## Catatan
Database SQLite lokal dibuat otomatis ketika aplikasi pertama kali dijalankan tanpa konfigurasi DATABASE_URL.
Jangan membagikan file .env atau kredensial akun.
