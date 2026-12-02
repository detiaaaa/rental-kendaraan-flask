from flask import Flask, jsonify, render_template, request

from models import Mobil, Motor, Pelanggan, Transaksi

app = Flask(__name__)

# ---------------------------------------------------------------
# Data sementara disimpan di list (tanpa database)
# ---------------------------------------------------------------
daftar_kendaraan = [
    Mobil(1, "Toyota Avanza", "BG 1234 AB", 350000, 7),
    Mobil(2, "Honda Brio", "BG 5678 CD", 300000, 5),
    Mobil(3, "Daihatsu Xenia", "BG 9012 EF", 330000, 7),
    Motor(4, "Honda Beat", "BG 3456 GH", 80000),
    Motor(5, "Yamaha NMAX", "BG 7890 IJ", 150000),
]
daftar_transaksi = []

# Penghitung id otomatis (dictionary)
counter = {"kendaraan": 5, "transaksi": 0}


# ---------------------------------------------------------------
# Fungsi bantu
# ---------------------------------------------------------------
def cari_kendaraan(id_kendaraan):
    for k in daftar_kendaraan:
        if k.id == id_kendaraan:
            return k
    return None


def cari_transaksi_berjalan(kendaraan):
    for t in daftar_transaksi:
        if t.kendaraan is kendaraan and t.status == "berjalan":
            return t
    return None


def plat_sudah_dipakai(plat, kecuali_id=None):
    for k in daftar_kendaraan:
        if k.plat.lower() == plat.lower() and k.id != kecuali_id:
            return True
    return False


def validasi_data_kendaraan(data):
    """Memeriksa input nama, plat, dan tarif. Mengembalikan (nama, plat, tarif, pesan_error)."""
    nama = str(data.get("nama", "")).strip()
    plat = str(data.get("plat", "")).strip()

    if not nama:
        return None, None, None, "Nama kendaraan tidak boleh kosong"
    if not plat:
        return None, None, None, "Plat nomor tidak boleh kosong"

    try:
        tarif = int(data.get("tarif_per_hari"))
    except (TypeError, ValueError):
        return None, None, None, "Tarif per hari harus berupa angka"
    if tarif <= 0:
        return None, None, None, "Tarif per hari harus lebih dari 0"

    return nama, plat, tarif, None


# ---------------------------------------------------------------
# Halaman web
# ---------------------------------------------------------------
@app.route("/")
def beranda():
    return render_template("index.html")


# ---------------------------------------------------------------
# API Kendaraan (CRUD + pencarian)
# ---------------------------------------------------------------
@app.route("/api/kendaraan", methods=["GET"])
def get_kendaraan():
    cari = request.args.get("cari", "").strip().lower()
    jenis = request.args.get("jenis", "").strip().lower()
    status = request.args.get("status", "").strip().lower()

    hasil = []
    for k in daftar_kendaraan:
        if cari and cari not in k.nama.lower() and cari not in k.plat.lower():
            continue
        if jenis and k.jenis().lower() != jenis:
            continue
        if status == "tersedia" and not k.tersedia:
            continue
        if status == "disewa" and k.tersedia:
            continue
        hasil.append(k.to_dict())

    return jsonify(hasil), 200


@app.route("/api/kendaraan/<int:id_kendaraan>", methods=["GET"])
def get_satu_kendaraan(id_kendaraan):
    kendaraan = cari_kendaraan(id_kendaraan)
    if kendaraan is None:
        return jsonify({"error": "Kendaraan tidak ditemukan"}), 404
    return jsonify(kendaraan.to_dict()), 200


@app.route("/api/kendaraan", methods=["POST"])
def tambah_kendaraan():
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Body JSON wajib diisi"}), 400

        nama, plat, tarif, pesan = validasi_data_kendaraan(data)
        if pesan:
            return jsonify({"error": pesan}), 400

        jenis = str(data.get("jenis", "")).strip().lower()
        if jenis not in ("mobil", "motor"):
            return jsonify({"error": "Jenis harus 'mobil' atau 'motor'"}), 400

        if plat_sudah_dipakai(plat):
            return jsonify({"error": "Plat nomor sudah terdaftar"}), 409

        counter["kendaraan"] += 1
        id_baru = counter["kendaraan"]

        if jenis == "mobil":
            try:
                kapasitas = int(data.get("kapasitas", 5))
            except (TypeError, ValueError):
                return jsonify({"error": "Kapasitas harus berupa angka"}), 400
            baru = Mobil(id_baru, nama, plat, tarif, kapasitas)
        else:
            baru = Motor(id_baru, nama, plat, tarif)

        daftar_kendaraan.append(baru)
        return jsonify({"pesan": f"{nama} berhasil ditambahkan", "data": baru.to_dict()}), 201
    except Exception:
        return jsonify({"error": "Terjadi kesalahan pada server"}), 500


@app.route("/api/kendaraan/<int:id_kendaraan>", methods=["PUT"])
def ubah_kendaraan(id_kendaraan):
    try:
        kendaraan = cari_kendaraan(id_kendaraan)
        if kendaraan is None:
            return jsonify({"error": "Kendaraan tidak ditemukan"}), 404

        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Body JSON wajib diisi"}), 400

        nama, plat, tarif, pesan = validasi_data_kendaraan(data)
        if pesan:
            return jsonify({"error": pesan}), 400

        if plat_sudah_dipakai(plat, kecuali_id=id_kendaraan):
            return jsonify({"error": "Plat nomor sudah dipakai kendaraan lain"}), 409

        kendaraan.ubah_data(nama, plat, tarif)
        return jsonify({"pesan": "Data kendaraan diperbarui", "data": kendaraan.to_dict()}), 200
    except Exception:
        return jsonify({"error": "Terjadi kesalahan pada server"}), 500


@app.route("/api/kendaraan/<int:id_kendaraan>", methods=["DELETE"])
def hapus_kendaraan(id_kendaraan):
    kendaraan = cari_kendaraan(id_kendaraan)
    if kendaraan is None:
        return jsonify({"error": "Kendaraan tidak ditemukan"}), 404
    if not kendaraan.tersedia:
        return jsonify({"error": "Kendaraan sedang disewa, tidak bisa dihapus"}), 409

    daftar_kendaraan.remove(kendaraan)
    return jsonify({"pesan": f"{kendaraan.nama} berhasil dihapus"}), 200


# ---------------------------------------------------------------
# API Sewa dan Pengembalian
# ---------------------------------------------------------------
@app.route("/api/sewa", methods=["POST"])
def sewa():
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Body JSON wajib diisi"}), 400

        nama = str(data.get("penyewa", "")).strip()
        no_hp = str(data.get("no_hp", "")).strip()
        if not nama:
            return jsonify({"error": "Nama penyewa tidak boleh kosong"}), 400
        if not no_hp.isdigit() or not (10 <= len(no_hp) <= 13):
            return jsonify({"error": "No HP harus 10-13 digit angka"}), 400

        try:
            id_kendaraan = int(data.get("id_kendaraan"))
            hari = int(data.get("hari"))
        except (TypeError, ValueError):
            return jsonify({"error": "id_kendaraan dan hari harus berupa angka"}), 400

        if hari <= 0:
            return jsonify({"error": "Jumlah hari harus lebih dari 0"}), 400

        kendaraan = cari_kendaraan(id_kendaraan)
        if kendaraan is None:
            return jsonify({"error": "Kendaraan tidak ditemukan"}), 404

        try:
            kendaraan.sewa(nama)
        except ValueError as e:
            return jsonify({"error": str(e)}), 409

        total = kendaraan.hitung_biaya(hari)
        counter["transaksi"] += 1
        transaksi = Transaksi(counter["transaksi"], kendaraan, Pelanggan(nama, no_hp), hari, total)
        daftar_transaksi.append(transaksi)

        return jsonify({
            "pesan": f"{kendaraan.nama} berhasil disewa oleh {nama}",
            "total_biaya": total,
            "transaksi": transaksi.to_dict(),
        }), 201
    except Exception:
        return jsonify({"error": "Terjadi kesalahan pada server"}), 500


@app.route("/api/kembali/<int:id_kendaraan>", methods=["POST"])
def kembali(id_kendaraan):
    kendaraan = cari_kendaraan(id_kendaraan)
    if kendaraan is None:
        return jsonify({"error": "Kendaraan tidak ditemukan"}), 404

    try:
        kendaraan.kembalikan()
    except ValueError as e:
        return jsonify({"error": str(e)}), 409

    transaksi = cari_transaksi_berjalan(kendaraan)
    if transaksi:
        transaksi.selesai()

    return jsonify({"pesan": f"{kendaraan.nama} sudah dikembalikan"}), 200


# ---------------------------------------------------------------
# API Riwayat Transaksi
# ---------------------------------------------------------------
@app.route("/api/transaksi", methods=["GET"])
def get_transaksi():
    # Transaksi terbaru ditampilkan paling atas
    hasil = [t.to_dict() for t in reversed(daftar_transaksi)]
    return jsonify(hasil), 200


# ---------------------------------------------------------------
# Penanganan error global
# ---------------------------------------------------------------
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Halaman atau endpoint tidak ditemukan"}), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"error": "Method tidak diizinkan untuk endpoint ini"}), 405


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Terjadi kesalahan pada server"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)