# Sistem Informasi Penjualan Bakso Cak Kholil

Prototype sistem informasi penjualan berbasis web yang dibuat menggunakan Python Flask dan template Tabler.

## Fitur

* Dashboard
* Menu Bakso
* Tambah Menu
* Transaksi
* Laporan
* Profil
* Navigasi antar halaman
* Form tambah menu
* Dropdown dan modal interaktif

## Teknologi

* Python
* Flask
* HTML
* CSS
* JavaScript
* Tabler

## Struktur Project

```text
bakso-cak-kholil/
├── static/
│   ├── css/
│   ├── img/
│   └── js/
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── laporan.html
│   ├── menu.html
│   ├── profil.html
│   ├── tambah_menu.html
│   └── transaksi.html
├── venv/
├── .gitignore
├── app.py
└── README.md
```

## Cara Menjalankan

Aktifkan virtual environment:

```powershell
venv\Scripts\activate
```

Jalankan aplikasi Flask:

```powershell
python app.py
```

Kemudian buka browser dan akses:

```text
http://127.0.0.1:5000
```

## Catatan

Project ini merupakan prototype untuk kebutuhan tugas ETS. Data menu, transaksi, dan laporan masih menggunakan data contoh dan belum menggunakan database.
