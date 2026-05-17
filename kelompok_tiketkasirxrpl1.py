from flask import Flask, render_template_string, request
import webbrowser
import threading

app = Flask(__name__)

# =========================
# DATA TIKET
# =========================

menu = {
    1: {"nama": "Festival", "harga": 150000},
    2: {"nama": "VIP", "harga": 350000},
    3: {"nama": "VVIP", "harga": 750000}
}

# =========================
# LINK WEBSITE
# =========================

WEB_URL = "http://127.0.0.1:5000"

# =========================
# HTML
# =========================

HTML = """

<!DOCTYPE html>
<html lang="id">

<head>

<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>Tiket Konser</title>

<style>

body{
    margin:0;
    font-family:Arial;
    background:#111;
    color:white;
    display:flex;
    justify-content:center;
    align-items:center;
    min-height:100vh;
}

.container{
    width:420px;
    background:#222;
    padding:30px;
    border-radius:20px;
    box-shadow:0 0 20px rgba(255,0,120,0.3);
}

h1{
    text-align:center;
    color:#ff2d7a;
}

.desc{
    text-align:center;
    color:#aaa;
    margin-bottom:20px;
}

label{
    display:block;
    margin-top:15px;
}

select,input{
    width:100%;
    padding:12px;
    margin-top:5px;
    border:none;
    border-radius:10px;
    background:#333;
    color:white;
}

button{
    width:100%;
    padding:14px;
    margin-top:20px;
    border:none;
    border-radius:12px;
    background:#ff2d7a;
    color:white;
    font-weight:bold;
    cursor:pointer;
}

button:hover{
    opacity:0.9;
}

.success{
    color:lime;
    font-weight:bold;
}

.fail{
    color:red;
    font-weight:bold;
}

.qr{
    text-align:center;
    margin-top:20px;
}

img{
    border-radius:12px;
}

.note{
    margin-top:25px;
    background:#2b2b2b;
    padding:15px;
    border-radius:15px;
}

.note h3{
    color:#ff2d7a;
}

.note p{
    color:#ccc;
    font-size:14px;
}

.wa-btn{
    display:block;
    text-align:center;
    text-decoration:none;
    background:#25D366;
    color:white;
    padding:14px;
    border-radius:12px;
    margin-top:20px;
    font-weight:bold;
}

</style>

</head>

<body>

<div class="container">

<h1>🎵 TIKET KONSER</h1>

<p class="desc">
Pembelian tiket konser online
</p>

<form method="POST">

<label>Pilih Tiket</label>

<select name="tiket">

{% for kode, item in menu.items() %}

<option value="{{kode}}">
{{item.nama}} - Rp {{item.harga}}
</option>

{% endfor %}

</select>

<label>Jumlah Tiket</label>
<input type="number" name="jumlah" required>

<label>Metode Pembayaran</label>

<select name="metode" id="metode" onchange="toggleBayar()">

<option value="CASH">Cash</option>
<option value="QRIS">QRIS</option>

</select>

<div id="cashBox">

<label>Uang Cash</label>
<input type="number" name="bayar">

</div>

<button type="submit">
LANJUT PEMBAYARAN
</button>

</form>

{% if hasil %}

<hr>

<p><b>Tiket:</b> {{hasil.nama}}</p>
<p><b>Total:</b> Rp {{hasil.total}}</p>

{% if status == "cash_gagal" %}

<p class="fail">
❌ Pembayaran Cash Gagal
</p>

{% endif %}

{% if status == "cash_berhasil" %}

<p><b>Kembalian:</b> Rp {{hasil.kembalian}}</p>

<p class="success">
✅ Pembayaran Cash Berhasil
</p>

{% endif %}

{% if status == "qris" %}

<div class="qr">

<img
src="https://api.qrserver.com/v1/create-qr-code/?size=220x220&data={{web_url}}/pembayaran"
width="220"
>

<p>
📱 Scan QR menggunakan HP
</p>

</div>

{% endif %}

{% endif %}

<div class="note">

<h3>📌 Note Pelanggan</h3>

<p>
E-ticket akan dikirim setelah pembayaran berhasil.
</p>

<p>
Jika ada kendala silahkan hubungi admin.
</p>

</div>

<a 
class="wa-btn"
href="https://wa.me/62895334188055"
target="_blank"
>
💬 Hubungi Admin
</a>

</div>

<script>

function toggleBayar(){

    let metode = document.getElementById("metode").value
    let cashBox = document.getElementById("cashBox")

    if(metode == "QRIS"){

        cashBox.style.display = "none"

    }else{

        cashBox.style.display = "block"

    }

}

</script>

</body>
</html>

"""

# =========================
# HALAMAN QRIS
# =========================

PEMBAYARAN_HTML = """

<!DOCTYPE html>
<html>

<head>

<title>QRIS</title>

<style>

body{
    background:#111;
    color:white;
    font-family:Arial;
    display:flex;
    justify-content:center;
    align-items:center;
    height:100vh;
}

.box{
    background:#222;
    padding:30px;
    border-radius:20px;
    width:350px;
    text-align:center;
}

button{
    width:100%;
    padding:14px;
    border:none;
    border-radius:12px;
    background:#00cc66;
    color:white;
    font-weight:bold;
    margin-top:20px;
    cursor:pointer;
}

</style>

</head>

<body>

<div class="box">

<h1>📱 Pembayaran QRIS</h1>

<p>Silahkan lanjutkan pembayaran tiket konser.</p>

<form action="/berhasil">

<button type="submit">
BAYAR SEKARANG
</button>

</form>

</div>

</body>

</html>

"""

# =========================
# HALAMAN BERHASIL
# =========================

BERHASIL_HTML = """

<!DOCTYPE html>
<html>

<head>

<title>Berhasil</title>

<style>

body{
    background:#111;
    color:white;
    font-family:Arial;
    display:flex;
    justify-content:center;
    align-items:center;
    height:100vh;
}

.box{
    background:#222;
    padding:30px;
    border-radius:20px;
    width:350px;
    text-align:center;
}

a{
    display:block;
    margin-top:20px;
    background:#ff2d7a;
    color:white;
    text-decoration:none;
    padding:12px;
    border-radius:12px;
}

</style>

</head>

<body>

<div class="box">

<h1>✅ Pembayaran Berhasil</h1>

<p>Terima kasih sudah membeli tiket konser.</p>

<a href="/">
Kembali
</a>

</div>

</body>

</html>

"""

# =========================
# HOME
# =========================

@app.route("/", methods=["GET", "POST"])
def home():

    hasil = None
    status = None

    if request.method == "POST":

        kode = int(request.form["tiket"])
        jumlah = int(request.form["jumlah"])
        metode = request.form["metode"]

        tiket = menu[kode]

        total = tiket["harga"] * jumlah

        if metode == "CASH":

            bayar = int(request.form["bayar"])

            if bayar < total:

                hasil = {
                    "nama": tiket["nama"],
                    "total": f"{total:,}"
                }

                status = "cash_gagal"

            else:

                hasil = {
                    "nama": tiket["nama"],
                    "total": f"{total:,}",
                    "kembalian": f"{bayar-total:,}"
                }

                status = "cash_berhasil"

        else:

            hasil = {
                "nama": tiket["nama"],
                "total": f"{total:,}"
            }

            status = "qris"

    return render_template_string(
        HTML,
        menu=menu,
        hasil=hasil,
        status=status,
        web_url=WEB_URL
    )

# =========================
# PEMBAYARAN
# =========================

@app.route("/pembayaran")
def pembayaran():

    return render_template_string(PEMBAYARAN_HTML)

# =========================
# BERHASIL
# =========================

@app.route("/berhasil")
def berhasil():

    return render_template_string(BERHASIL_HTML)

# =========================
# AUTO OPEN WEBSITE
# =========================

def buka_browser():
    webbrowser.open("http://127.0.0.1:5000")

# =========================
# RUN
# =========================

if __name__ == "__main__":

    threading.Timer(1.5, buka_browser).start()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )