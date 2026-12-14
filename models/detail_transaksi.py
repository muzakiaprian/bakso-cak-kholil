from models import db


class DetailTransaksi(db.Model):
    __tablename__ = "detail_transaksi"

    id = db.Column(db.Integer, primary_key=True)
    transaksi_id = db.Column(
        db.Integer,
        db.ForeignKey("transaksi.id"),
        nullable=False
    )
    menu_id = db.Column(
        db.Integer,
        db.ForeignKey("menu.id"),
        nullable=False
    )
    jumlah = db.Column(db.Integer, nullable=False)
    harga_satuan = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Integer, nullable=False)

    transaksi = db.relationship("Transaksi", back_populates="detail")
    menu = db.relationship("Menu", back_populates="detail_transaksi")
