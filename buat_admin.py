from getpass import getpass

from app import app, db
from models.user import User

with app.app_context():
    username = input("Username admin: ").strip()
    nama = input("Nama admin: ").strip()
    email = input("Email admin: ").strip()
    password = getpass("Password admin: ")

    if not username or not nama or not email or not password:
        print("Semua data wajib diisi.")
    elif User.query.filter_by(username=username).first():
        print("Username sudah digunakan.")
    elif User.query.filter_by(email=email).first():
        print("Email sudah digunakan.")
    else:
        admin = User(
            nama=nama,
            username=username,
            email=email,
            role="admin"
        )

        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        print("Akun admin berhasil dibuat!")