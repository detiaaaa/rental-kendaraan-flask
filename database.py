import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime

from models import Mobil, Motor, Pelanggan, Transaksi

# Lokasi file database (bisa diubah lewat environment variable DB_PATH)
DB_PATH = os.environ.get("DB_PATH", "rental.db")


@contextmanager
def koneksi():
    """Membuka koneksi ke database, otomatis commit dan menutup koneksi."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Membuat tabel jika belum ada, dan mengisi data awal saat database masih kosong."""
    folder = os.path.dirname(DB_PATH)
    if folder:
        os.makedirs(folder, exist_ok=True)

    with koneksi() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS kendaraan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                jenis TEXT NOT NULL,
                nama TEXT NOT NULL,
                plat TEXT NOT NULL,
                tarif_per_hari INTEGER NOT NULL,
                kapasitas INTEGER,
                tersedia INTEGER NOT NULL DEFAULT 1,
                penyewa TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transaksi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kendaraan_id INTEGER NOT NULL,
                kendaraan_nama TEXT NOT NULL,
                penyewa TEXT NOT NULL,
                no_hp TEXT NOT NULL,
                hari INTEGER NOT NULL,
                total INTEGER NOT NULL,
                tanggal TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        jumlah = conn.execute("SELECT COUNT(*) FROM kendaraan").fetchone()[0]
        if jumlah == 0:
            data_awal = [
                ("mobil", "Toyota Avanza", "BG 1234 AB", 350000, 7),
                ("mobil", "Honda Brio", "BG 5678 CD", 300000, 5),
                ("mobil", "Daihatsu Xenia", "BG 9012 EF", 330000, 7),
                ("motor", "Honda Beat", "BG 3456 GH", 80000, None),
                ("motor", "Yamaha NMAX", "BG 7890 IJ", 150000, None),
            ]
            conn.executemany(
                "INSERT INTO kendaraan (jenis, nama, plat, tarif_per_hari, kapasitas) "
                "VALUES (?, ?, ?, ?, ?)",
                data_awal,
            )


# ---------------------------------------------------------------
# Mengubah baris database menjadi object (OOP)
# ---------------------------------------------------------------
def _buat_kendaraan(row):
    if row["jenis"] == "mobil":
        k = Mobil(row["id"], row["nama"], row["plat"], row["tarif_per_hari"], row["kapasitas"])
    else:
        k = Motor(row["id"], row["nama"], row["plat"], row["tarif_per_hari"])
    if not row["tersedia"]:
        k.sewa(row["penyewa"])  # pulihkan status "sedang disewa"
    return k


# ---------------------------------------------------------------
# Kendaraan
# ---------------------------------------------------------------
def ambil_kendaraan(cari="", jenis="", status=""):
    sql = "SELECT * FROM kendaraan WHERE 1=1"
    param = []
    if cari:
        sql += " AND (LOWER(nama) LIKE ? OR LOWER(plat) LIKE ?)"
        kata = f"%{cari.lower()}%"
        param += [kata, kata]
    if jenis:
        sql += " AND jenis = ?"
        param.append(jenis.lower())
    if status == "tersedia":
        sql += " AND tersedia = 1"
    elif status == "disewa":
        sql += " AND tersedia = 0"
    sql += " ORDER BY id"

    with koneksi() as conn:
        rows = conn.execute(sql, param).fetchall()
    return [_buat_kendaraan(r) for r in rows]


def ambil_satu_kendaraan(id_kendaraan):
    with koneksi() as conn:
        row = conn.execute("SELECT * FROM kendaraan WHERE id = ?", (id_kendaraan,)).fetchone()
    return _buat_kendaraan(row) if row else None


def plat_sudah_dipakai(plat, kecuali_id=None):
    with koneksi() as conn:
        row = conn.execute(
            "SELECT id FROM kendaraan WHERE LOWER(plat) = ? AND id != ?",
            (plat.lower(), kecuali_id or 0),
        ).fetchone()
    return row is not None


def tambah_kendaraan(jenis, nama, plat, tarif, kapasitas=None):
    with koneksi() as conn:
        cur = conn.execute(
            "INSERT INTO kendaraan (jenis, nama, plat, tarif_per_hari, kapasitas) "
            "VALUES (?, ?, ?, ?, ?)",
            (jenis, nama, plat, tarif, kapasitas),
        )
        id_baru = cur.lastrowid
    return ambil_satu_kendaraan(id_baru)


def ubah_kendaraan(id_kendaraan, nama, plat, tarif):
    with koneksi() as conn:
        conn.execute(
            "UPDATE kendaraan SET nama = ?, plat = ?, tarif_per_hari = ? WHERE id = ?",
            (nama, plat, tarif, id_kendaraan),
        )


def hapus_kendaraan(id_kendaraan):
    with koneksi() as conn:
        conn.execute("DELETE FROM kendaraan WHERE id = ?", (id_kendaraan,))


def simpan_status(kendaraan):
    """Menyimpan status tersedia/disewa dari object kendaraan ke database."""
    with koneksi() as conn:
        conn.execute(
            "UPDATE kendaraan SET tersedia = ?, penyewa = ? WHERE id = ?",
            (1 if kendaraan.tersedia else 0, kendaraan.penyewa, kendaraan.id),
        )


# ---------------------------------------------------------------
# Transaksi
# ---------------------------------------------------------------
def tambah_transaksi(kendaraan, pelanggan, hari, total):
    tanggal = datetime.now()
    with koneksi() as conn:
        cur = conn.execute(
            "INSERT INTO transaksi (kendaraan_id, kendaraan_nama, penyewa, no_hp, hari, total, tanggal, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, 'berjalan')",
            (kendaraan.id, kendaraan.nama, pelanggan.nama, pelanggan.no_hp, hari, total, tanggal.isoformat()),
        )
        id_baru = cur.lastrowid
    return Transaksi(id_baru, kendaraan.nama, pelanggan, hari, total, tanggal)


def selesaikan_transaksi(id_kendaraan):
    with koneksi() as conn:
        conn.execute(
            "UPDATE transaksi SET status = 'selesai' WHERE kendaraan_id = ? AND status = 'berjalan'",
            (id_kendaraan,),
        )


def ambil_transaksi():
    with koneksi() as conn:
        rows = conn.execute("SELECT * FROM transaksi ORDER BY id DESC").fetchall()
    return [
        Transaksi(
            r["id"], r["kendaraan_nama"], Pelanggan(r["penyewa"], r["no_hp"]),
            r["hari"], r["total"], datetime.fromisoformat(r["tanggal"]), r["status"],
        )
        for r in rows
    ]