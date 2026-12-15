import os
import uuid
from pathlib import Path
from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, jsonify
)
from dotenv import load_dotenv
from flask_wtf.csrf import CSRFProtect, generate_csrf

from models import db

load_dotenv()

app = Flask(__name__)

if os.getenv("VERCEL"):
    app.instance_path = "/tmp/instance"

Path(app.instance_path).mkdir(parents=True, exist_ok=True)

secret_key = os.getenv("SECRET_KEY")

if not secret_key:
    if os.getenv("APP_ENV") == "production":
        raise RuntimeError("SECRET_KEY wajib diatur pada lingkungan produksi.")

    secret_key = "development-only-change-this-key"

app.config["SECRET_KEY"] = secret_key

# Keamanan session dan cookie
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("APP_ENV") == "production"
)

csrf = CSRFProtect(app)

database_url = os.getenv("DATABASE_URL", "").strip()

if not database_url:
    database_url = "sqlite:///" + str(
        Path(app.instance_path) / "bakso.db"
    ).replace("\\", "/")
elif database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://", "postgresql+psycopg://", 1
    )
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace(
        "postgresql://", "postgresql+psycopg://", 1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

from models.user import User
from models.menu import Menu
from models.transaksi import Transaksi
from models.detail_transaksi import DetailTransaksi

with app.app_context():
    db.create_all()


# =====================================
# AUTENTIKASI
# =====================================

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "warning")
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "user_id" not in session:
                flash("Silakan login terlebih dahulu.", "warning")
                return redirect(url_for("login"))

            if session.get("user_role") not in roles:
                flash("Anda tidak memiliki akses ke halaman ini.", "danger")
                return redirect(url_for("dashboard"))

            return view(*args, **kwargs)

        return wrapped_view

    return decorator


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session.clear()
            session["user_id"] = user.id
            session["user_nama"] = user.nama
            session["user_role"] = user.role

            flash("Login berhasil. Selamat datang!", "success")
            return redirect(url_for("dashboard"))

        flash("Username atau password salah.", "danger")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("Anda berhasil logout.", "success")
    return redirect(url_for("login"))


@app.context_processor
def inject_user():
    return {
        "current_user": session.get("user_nama"),
        "current_role": session.get("user_role")
    }


# =====================================
# DASHBOARD
# =====================================

@app.route("/")
@login_required
def dashboard():
    return render_template("dashboard.html")


# =====================================
# KELOLA MENU
# =====================================

@app.route("/menu")
@role_required("admin")
def menu():
    daftar_menu = Menu.query.order_by(Menu.id.desc()).all()

    total_menu = len(daftar_menu)

    total_kategori = db.session.query(
        Menu.kategori
    ).distinct().count()

    makanan = [
        item for item in daftar_menu
        if item.kategori.lower() == "makanan"
    ]

    minuman = [
        item for item in daftar_menu
        if item.kategori.lower() == "minuman"
    ]

    return render_template(
        "menu.html",
        daftar_menu=daftar_menu,
        makanan=makanan,
        minuman=minuman,
        total_menu=total_menu,
        total_kategori=total_kategori
    )


@app.route("/tambah-menu", methods=["GET", "POST"])
@role_required("admin")
def tambah_menu():
    if request.method == "POST":
        nama = request.form.get("nama", "").strip()
        kategori = request.form.get("kategori", "").strip()
        harga = request.form.get("harga", "").strip()
        stok = request.form.get("stok", "0").strip()
        status = request.form.get("status", "").strip()

        if not nama or not kategori or not harga or not status:
            flash("Semua informasi wajib diisi.", "danger")
            return redirect(url_for("tambah_menu"))

        if kategori not in ["Makanan", "Minuman"]:
            flash("Kategori tidak valid.", "danger")
            return redirect(url_for("tambah_menu"))

        try:
            harga = int(harga)
            stok = int(stok)

            if harga <= 0 or stok < 0:
                raise ValueError

        except ValueError:
            flash("Harga harus lebih dari 0 dan stok tidak boleh negatif.", "danger")
            return redirect(url_for("tambah_menu"))

        if status not in ["tersedia", "tidak_tersedia"]:
            flash("Status menu tidak valid.", "danger")
            return redirect(url_for("tambah_menu"))

        menu_baru = Menu(
            nama=nama,
            kategori=kategori,
            harga=harga,
            stok=stok,
            status=status
        )

        db.session.add(menu_baru)
        db.session.commit()

        flash("Menu berhasil ditambahkan!", "success")
        return redirect(url_for("menu"))

    return render_template("tambah_menu.html")


@app.route("/edit-menu/<int:id>", methods=["GET", "POST"])
@role_required("admin")
def edit_menu(id):
    item = db.session.get(Menu, id)

    if item is None:
        flash("Menu tidak ditemukan.", "danger")
        return redirect(url_for("menu"))

    if request.method == "POST":
        nama = request.form.get("nama", "").strip()
        kategori = request.form.get("kategori", "").strip()
        harga = request.form.get("harga", "").strip()
        stok = request.form.get("stok", "").strip()
        status = request.form.get("status", "").strip()

        if not nama or not kategori or not harga or not stok or not status:
            flash("Semua informasi wajib diisi.", "danger")
            return redirect(url_for("edit_menu", id=id))

        if kategori not in ["Makanan", "Minuman"]:
            flash("Kategori tidak valid.", "danger")
            return redirect(url_for("edit_menu", id=id))

        try:
            harga = int(harga)
            stok = int(stok)

            if harga <= 0 or stok < 0:
                raise ValueError

        except ValueError:
            flash("Harga harus lebih dari 0 dan stok tidak boleh negatif.", "danger")
            return redirect(url_for("edit_menu", id=id))

        if status not in ["tersedia", "tidak_tersedia"]:
            flash("Status menu tidak valid.", "danger")
            return redirect(url_for("edit_menu", id=id))

        item.nama = nama
        item.kategori = kategori
        item.harga = harga
        item.stok = stok
        item.status = status

        db.session.commit()

        flash("Menu berhasil diperbarui!", "success")
        return redirect(url_for("menu"))

    return render_template("edit_menu.html", item=item)


@app.route("/hapus-menu/<int:id>", methods=["POST"])
@role_required("admin")
def hapus_menu(id):
    item = db.session.get(Menu, id)

    if item is None:
        flash("Menu tidak ditemukan.", "danger")
        return redirect(url_for("menu"))

    try:
        if item.detail_transaksi:
            item.status = "tidak_tersedia"
            flash(
                "Menu sudah memiliki riwayat transaksi. Menu dinonaktifkan agar riwayat tetap aman.",
                "warning"
            )
        else:
            db.session.delete(item)
            flash("Menu berhasil dihapus!", "success")

        db.session.commit()

    except Exception:
        db.session.rollback()
        app.logger.exception("Gagal menghapus menu")
        flash("Terjadi kesalahan saat menghapus menu.", "danger")

    return redirect(url_for("menu"))


# =====================================
# TRANSAKSI
# =====================================

@app.route("/transaksi", methods=["GET", "POST"])
@role_required("admin", "kasir")
def transaksi():

    if request.method == "POST":

        menu_ids = request.form.getlist("menu_id")
        jumlahs = request.form.getlist("jumlah")

        metode = request.form.get(
            "metode_pembayaran", ""
        ).strip()

        if metode not in ["Tunai", "QRIS", "Transfer"]:
            flash("Metode pembayaran tidak valid.", "danger")
            return redirect(url_for("transaksi"))

        if not menu_ids or len(menu_ids) != len(jumlahs):
            flash("Silakan pilih menu dan jumlah pesanan.", "danger")
            return redirect(url_for("transaksi"))

        pesanan = {}

        try:
            for menu_id, jumlah in zip(menu_ids, jumlahs):
                menu_id = int(menu_id)
                jumlah = int(jumlah)

                if jumlah <= 0:
                    raise ValueError

                pesanan[menu_id] = pesanan.get(menu_id, 0) + jumlah

        except ValueError:
            flash("Menu atau jumlah pesanan tidak valid.", "danger")
            return redirect(url_for("transaksi"))

        daftar_pesanan = []
        total_harga = 0

        for menu_id, jumlah in pesanan.items():

            item = db.session.get(Menu, menu_id)

            if item is None or item.status != "tersedia":
                flash("Menu tidak ditemukan atau tidak tersedia.", "danger")
                return redirect(url_for("transaksi"))

            if item.stok < jumlah:
                flash(f"Stok {item.nama} tidak mencukupi.", "danger")
                return redirect(url_for("transaksi"))

            subtotal = item.harga * jumlah
            total_harga += subtotal

            daftar_pesanan.append({
                "menu": item,
                "jumlah": jumlah,
                "subtotal": subtotal
            })

        transaksi_baru = Transaksi(
            kode_transaksi=(
                "TRX-"
                + datetime.now().strftime("%Y%m%d%H%M%S")
                + "-"
                + uuid.uuid4().hex[:4].upper()
            ),
            user_id=session["user_id"],
            total_harga=total_harga,
            metode_pembayaran=metode,
            status="selesai"
        )

        try:
            db.session.add(transaksi_baru)
            db.session.flush()

            for pesanan_item in daftar_pesanan:

                item = pesanan_item["menu"]

                detail = DetailTransaksi(
                    transaksi_id=transaksi_baru.id,
                    menu_id=item.id,
                    jumlah=pesanan_item["jumlah"],
                    harga_satuan=item.harga,
                    subtotal=pesanan_item["subtotal"]
                )

                item.stok -= pesanan_item["jumlah"]

                if item.stok == 0:
                    item.status = "habis"

                db.session.add(detail)

            db.session.commit()

            flash(
                f"Transaksi {transaksi_baru.kode_transaksi} berhasil disimpan!",
                "success"
            )

        except Exception:
            db.session.rollback()
            flash("Transaksi gagal disimpan.", "danger")

        return redirect(url_for("transaksi"))

    daftar_menu = Menu.query.filter(
        Menu.status == "tersedia",
        Menu.stok > 0
    ).order_by(Menu.nama.asc()).all()

    daftar_transaksi = Transaksi.query.order_by(
        Transaksi.tanggal_transaksi.desc()
    ).all()

    total_transaksi = Transaksi.query.count()

    transaksi_selesai = Transaksi.query.filter_by(
        status="selesai"
    ).count()

    transaksi_proses = Transaksi.query.filter_by(
        status="pending"
    ).count()

    return render_template(
        "transaksi.html",
        daftar_menu=daftar_menu,
        daftar_transaksi=daftar_transaksi,
        total_transaksi=total_transaksi,
        transaksi_selesai=transaksi_selesai,
        transaksi_proses=transaksi_proses
    )


# =====================================
# LAPORAN PENJUALAN
# =====================================

@app.route("/laporan")
@role_required("admin")
def laporan():

    total_transaksi = Transaksi.query.filter_by(
        status="selesai"
    ).count()

    total_pendapatan = db.session.query(
        db.func.coalesce(
            db.func.sum(Transaksi.total_harga), 0
        )
    ).filter_by(status="selesai").scalar()

    total_menu_terjual = db.session.query(
        db.func.coalesce(
            db.func.sum(DetailTransaksi.jumlah), 0
        )
    ).join(
        Transaksi,
        DetailTransaksi.transaksi_id == Transaksi.id
    ).filter(
        Transaksi.status == "selesai"
    ).scalar()

    ringkasan_menu = db.session.query(
        Menu.nama.label("nama"),
        db.func.coalesce(
            db.func.sum(
                db.case(
                    (Transaksi.status == "selesai", DetailTransaksi.jumlah),
                    else_=0
                )
            ), 0
        ).label("terjual"),
        db.func.coalesce(
            db.func.sum(
                db.case(
                    (Transaksi.status == "selesai", DetailTransaksi.subtotal),
                    else_=0
                )
            ), 0
        ).label("pendapatan")
    ).outerjoin(
        DetailTransaksi,
        DetailTransaksi.menu_id == Menu.id
    ).outerjoin(
        Transaksi,
        Transaksi.id == DetailTransaksi.transaksi_id
    ).group_by(
        Menu.id,
        Menu.nama
    ).order_by(
        db.func.sum(DetailTransaksi.jumlah).desc()
    ).all()

    return render_template(
        "laporan.html",
        total_transaksi=total_transaksi,
        total_pendapatan=total_pendapatan,
        total_menu_terjual=total_menu_terjual,
        ringkasan_menu=ringkasan_menu
    )


# =====================================
# PROFIL USAHA
# =====================================

@app.route("/profil")
@role_required("admin")
def profil():
    return render_template("profil.html")


# =====================================
# REST API MENU
# =====================================

@app.route("/api/menu", methods=["GET"])
@login_required
def api_menu():

    daftar_menu = Menu.query.order_by(Menu.id.asc()).all()

    data_menu = []

    for item in daftar_menu:
        data_menu.append({
            "id": item.id,
            "nama": item.nama,
            "kategori": item.kategori,
            "harga": item.harga,
            "stok": item.stok,
            "status": item.status
        })

    return jsonify({
        "status": "success",
        "pesan": "Data menu berhasil diambil",
        "jumlah_data": len(data_menu),
        "data": data_menu
    }), 200


# =====================================
# REST API DETAIL MENU
# =====================================

@app.route("/api/menu/<int:id>", methods=["GET"])
@login_required
def api_detail_menu(id):

    item = db.session.get(Menu, id)

    if item is None:
        return jsonify({
            "status": "error",
            "pesan": "Menu tidak ditemukan"
        }), 404

    return jsonify({
        "status": "success",
        "data": {
            "id": item.id,
            "nama": item.nama,
            "kategori": item.kategori,
            "harga": item.harga,
            "stok": item.stok,
            "status": item.status
        }
    }), 200


# =====================================
# MENJALANKAN APLIKASI
# =====================================


# =====================================
# REST API SEMUA TRANSAKSI
# =====================================

@app.route("/api/transaksi", methods=["GET"])
@login_required
def api_transaksi():

    daftar_transaksi = Transaksi.query.order_by(
        Transaksi.tanggal_transaksi.desc()
    ).all()

    data_transaksi = []

    for transaksi_item in daftar_transaksi:

        detail_pesanan = []

        for detail in transaksi_item.detail:
            detail_pesanan.append({
                "nama_menu": detail.menu.nama,
                "jumlah": detail.jumlah,
                "harga_satuan": detail.harga_satuan,
                "subtotal": detail.subtotal
            })

        data_transaksi.append({
            "id": transaksi_item.id,
            "kode_transaksi": transaksi_item.kode_transaksi,
            "tanggal": transaksi_item.tanggal_transaksi.strftime("%d-%m-%Y %H:%M"),
            "kasir": transaksi_item.user.nama,
            "detail_pesanan": detail_pesanan,
            "total_harga": transaksi_item.total_harga,
            "metode_pembayaran": transaksi_item.metode_pembayaran,
            "status": transaksi_item.status
        })

    return jsonify({
        "status": "success",
        "pesan": "Data transaksi berhasil diambil",
        "jumlah_data": len(data_transaksi),
        "data": data_transaksi
    }), 200


# =====================================
# REST API DETAIL TRANSAKSI
# =====================================

@app.route("/api/transaksi/<int:id>", methods=["GET"])
@login_required
def api_detail_transaksi(id):

    transaksi_item = db.session.get(Transaksi, id)

    if transaksi_item is None:
        return jsonify({
            "status": "error",
            "pesan": "Transaksi tidak ditemukan"
        }), 404

    detail_pesanan = []

    for detail in transaksi_item.detail:
        detail_pesanan.append({
            "nama_menu": detail.menu.nama,
            "jumlah": detail.jumlah,
            "harga_satuan": detail.harga_satuan,
            "subtotal": detail.subtotal
        })

    return jsonify({
        "status": "success",
        "data": {
            "id": transaksi_item.id,
            "kode_transaksi": transaksi_item.kode_transaksi,
            "tanggal": transaksi_item.tanggal_transaksi.strftime("%d-%m-%Y %H:%M"),
            "kasir": transaksi_item.user.nama,
            "detail_pesanan": detail_pesanan,
            "total_harga": transaksi_item.total_harga,
            "metode_pembayaran": transaksi_item.metode_pembayaran,
            "status": transaksi_item.status
        }
    }), 200


# =====================================
# REST API TAMBAH TRANSAKSI (POST)
# =====================================


@app.route("/api/csrf-token", methods=["GET"])
@login_required
def api_csrf_token():
    return jsonify({
        "status": "success",
        "csrf_token": generate_csrf()
    })


@app.route("/api/transaksi", methods=["POST"])
@login_required
def api_tambah_transaksi():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "pesan": "Data JSON tidak valid"
        }), 400

    daftar_pesanan = data.get("pesanan")
    metode_pembayaran = data.get("metode_pembayaran")

    if not isinstance(daftar_pesanan, list) or not daftar_pesanan:
        return jsonify({
            "status": "error",
            "pesan": "Daftar pesanan wajib diisi"
        }), 400

    if metode_pembayaran not in ["Tunai", "QRIS", "Transfer"]:
        return jsonify({
            "status": "error",
            "pesan": "Metode pembayaran tidak valid"
        }), 400

    pesanan = {}

    for item in daftar_pesanan:

        if not isinstance(item, dict):
            return jsonify({
                "status": "error",
                "pesan": "Format pesanan tidak valid"
            }), 400

        menu_id = item.get("menu_id")
        jumlah = item.get("jumlah")

        if (
            isinstance(menu_id, bool)
            or not isinstance(menu_id, int)
            or menu_id <= 0
            or isinstance(jumlah, bool)
            or not isinstance(jumlah, int)
            or jumlah <= 0
        ):
            return jsonify({
                "status": "error",
                "pesan": "ID menu dan jumlah harus berupa bilangan bulat positif"
            }), 400

        pesanan[menu_id] = pesanan.get(menu_id, 0) + jumlah

    total_harga = 0
    detail_data = []

    try:
        for menu_id, jumlah in pesanan.items():

            menu = db.session.get(Menu, menu_id)

            if menu is None:
                return jsonify({
                    "status": "error",
                    "pesan": f"Menu dengan ID {menu_id} tidak ditemukan"
                }), 404

            if menu.status != "tersedia" or menu.stok < jumlah:
                return jsonify({
                    "status": "error",
                    "pesan": f"Stok menu {menu.nama} tidak mencukupi"
                }), 400

            subtotal = menu.harga * jumlah
            total_harga += subtotal

            detail_data.append({
                "menu": menu,
                "jumlah": jumlah,
                "harga_satuan": menu.harga,
                "subtotal": subtotal
            })

        transaksi_baru = Transaksi(
            kode_transaksi=f"TRX-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}",
            user_id=session["user_id"],
            total_harga=total_harga,
            metode_pembayaran=metode_pembayaran,
            status="selesai"
        )

        db.session.add(transaksi_baru)
        db.session.flush()

        for item in detail_data:

            menu = item["menu"]

            detail_baru = DetailTransaksi(
                transaksi_id=transaksi_baru.id,
                menu_id=menu.id,
                jumlah=item["jumlah"],
                harga_satuan=item["harga_satuan"],
                subtotal=item["subtotal"]
            )

            db.session.add(detail_baru)

            menu.stok -= item["jumlah"]

            if menu.stok == 0:
                menu.status = "habis"

        db.session.commit()

        return jsonify({
            "status": "success",
            "pesan": "Transaksi berhasil dibuat",
            "data": {
                "id": transaksi_baru.id,
                "kode_transaksi": transaksi_baru.kode_transaksi,
                "total_harga": transaksi_baru.total_harga,
                "metode_pembayaran": transaksi_baru.metode_pembayaran,
                "status": transaksi_baru.status
            }
        }), 201

    except Exception:
        db.session.rollback()
        app.logger.exception("Gagal membuat transaksi melalui API")

        return jsonify({
            "status": "error",
            "pesan": "Terjadi kesalahan saat menyimpan transaksi"
        }), 500

if __name__ == "__main__":
    app.run(debug=True)


