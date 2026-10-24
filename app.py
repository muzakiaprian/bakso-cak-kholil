from flask import Flask, render_template

app = Flask(__name__)


@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/menu")
def menu():
    return render_template("menu.html")


@app.route("/tambah-menu")
def tambah_menu():
    return render_template("tambah_menu.html")


@app.route("/transaksi")
def transaksi():
    return render_template("transaksi.html")


@app.route("/laporan")
def laporan():
    return render_template("laporan.html")


@app.route("/profil")
def profil():
    return render_template("profil.html")


if __name__ == "__main__":
    app.run(debug=True)