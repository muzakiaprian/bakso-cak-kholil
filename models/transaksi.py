from datetime import datetime
from models import db


class Transaksi(db.Model):
    __tablename__ = "transaksi"

    id = db.Column(db.Integer, primary_key=True)
    kode_transaksi = db.Column(db.String(50), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    total_harga = db.Column(db.Integer, nullable=False, default=0)
    metode_pembayaran = db.Column(db.String(30))
    status = db.Column(db.String(20), nullable=False, default="pending")
    tanggal_transaksi = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", back_populates="transaksi")
    detail = db.relationship(
        "DetailTransaksi",
        back_populates="transaksi",
        cascade="all, delete-orphan"
    )
