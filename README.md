# Rental Kendaraan

Aplikasi web untuk menyewa mobil dan motor. Pengguna dapat melihat daftar kendaraan, mencari dan memfilter, menyewa, mengembalikan, serta mengelola data kendaraan. Seluruh data tersimpan permanen di database SQLite.

Dibuat sebagai tugas proyek **Pemrograman, API, dan Docker** dengan Python (Flask), REST API (JSON), SQLite, dan Docker.

## Identitas Mahasiswa
- Nama  : Detia Cindo Hameva
- NIM   : 2371020127
- Kelas : 7C

## Tautan
- Repositori GitHub : https://github.com/detiaaaa/rental-kendaraan-flask
- Video Tutorial    : https://drive.google.com/drive/folders/1wJ1x1br7Pp50SkX4XNO6Y3M06PDDZ8e-

---

## 1. Gambaran Aplikasi

Aplikasi terdiri dari dua bagian yang saling berkomunikasi lewat API:

```
Browser (index.html + JavaScript)
        |  request (JSON)       ^  response (JSON + status code)
        v                       |
Flask (app.py)  -- REST API
        |
        v
database.py  -- fungsi akses data
        |
        v
SQLite (rental.db)
```

1. Pengguna membuka halaman web (`index.html`).
2. JavaScript di halaman mengirim request ke API Flask memakai `fetch`.
3. Flask memvalidasi input, memproses lewat class OOP, lalu membaca atau menyimpan data di SQLite.
4. Flask membalas dengan JSON dan HTTP status code. Halaman menampilkan hasilnya.

## 2. Fitur

| Fitur | Penjelasan |
|---|---|
| Daftar kendaraan | Menampilkan nama, jenis, plat, tarif, dan status (Tersedia atau Disewa) |
| Pencarian dan filter | Cari berdasarkan nama atau plat, filter berdasarkan jenis dan status |
| Sewa kendaraan | Isi nama, nomor HP, dan jumlah hari. Total biaya dihitung otomatis |
| Pengembalian | Tombol **Kembalikan** mengubah status kembali menjadi Tersedia |
| Kelola kendaraan | Tambah, ubah, dan hapus kendaraan |
| Riwayat transaksi | Tabel semua penyewaan beserta status (berjalan atau selesai) |
| Penyimpanan permanen | Data tidak hilang saat aplikasi dimatikan |

### Aturan perhitungan biaya
- **Mobil**: tarif x jumlah hari. Sewa **7 hari atau lebih** mendapat diskon **10%**.
- **Motor**: tarif x jumlah hari, ditambah biaya sewa helm tetap **Rp10.000**.

## 3. Teknologi

| Bagian | Teknologi |
|---|---|
| Bahasa dan framework | Python 3, Flask |
| Database | SQLite (modul `sqlite3` bawaan Python) |
| Tampilan | HTML, CSS, JavaScript (fetch API) |
| Format data | JSON |
| Container | Docker dan Docker Compose |
| Version control | Git dan GitHub |

## 4. Struktur Proyek

```
rental-kendaraan/
├── app.py               # Aplikasi Flask: route, validasi, dan error handling
├── database.py          # Seluruh akses database (query SQL)
├── models.py            # Class OOP: Kendaraan, Mobil, Motor, Pelanggan, Transaksi
├── templates/
│   └── index.html       # Halaman web beserta JavaScript
├── static/
│   └── style.css        # Tampilan
├── requirements.txt     # Daftar library Python
├── Dockerfile           # Resep membungkus aplikasi menjadi container
├── docker-compose.yml   # Menjalankan container dengan penyimpanan data
└── README.md
```

## 5. Penerapan Konsep Pemrograman

### OOP (`models.py`)
| Pilar | Penerapan |
|---|---|
| **Encapsulation** | Atribut diawali `_` (privat) dan dibaca lewat `@property`, misalnya `_tersedia` dan `_tarif_per_hari` |
| **Inheritance** | `Mobil` dan `Motor` mewarisi class induk `Kendaraan` |
| **Polymorphism** | Method `hitung_biaya()` ditulis ulang di `Mobil` (diskon) dan `Motor` (biaya helm) |

### Struktur data dan logika
- **List** untuk menampung daftar kendaraan dan transaksi.
- **Dictionary** untuk format data JSON (`to_dict()`) dan data awal.
- **Percabangan** (`if/elif/else`) untuk validasi input dan aturan diskon.
- **Perulangan** (`for`) untuk menyusun daftar hasil.
- **Function** terstruktur, misalnya `validasi_data_kendaraan()`.

## 6. REST API

Semua respons berformat JSON.

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/api/kendaraan` | Daftar kendaraan. Opsional: `?cari=`, `?jenis=`, `?status=` |
| GET | `/api/kendaraan/<id>` | Detail satu kendaraan |
| POST | `/api/kendaraan` | Tambah kendaraan |
| PUT | `/api/kendaraan/<id>` | Ubah kendaraan |
| DELETE | `/api/kendaraan/<id>` | Hapus kendaraan |
| POST | `/api/sewa` | Sewa kendaraan |
| POST | `/api/kembali/<id>` | Kembalikan kendaraan |
| GET | `/api/transaksi` | Riwayat transaksi |

### Contoh: menyewa kendaraan
Request `POST /api/sewa`:
```json
{
  "id_kendaraan": 1,
  "penyewa": "Dewi",
  "no_hp": "081234567890",
  "hari": 7
}
```
Respons `201 Created`:
```json
{
  "pesan": "Toyota Avanza berhasil disewa oleh Dewi",
  "total_biaya": 2205000,
  "transaksi": { "id": 1, "status": "berjalan", "hari": 7 }
}
```

## 7. Penanganan Error

Aplikasi memakai `try-except` dan validasi input agar tidak crash, serta mengembalikan pesan dan status code yang informatif.

| Status | Kapan terjadi | Contoh pesan |
|---|---|---|
| 400 Bad Request | Input kosong atau tidak valid | "Nama penyewa tidak boleh kosong", "Jumlah hari harus lebih dari 0", "No HP harus 10-13 digit angka" |
| 404 Not Found | Data atau endpoint tidak ada | "Kendaraan tidak ditemukan" |
| 405 Method Not Allowed | Method salah untuk endpoint | "Method tidak diizinkan untuk endpoint ini" |
| 409 Conflict | Bertabrakan dengan kondisi data | "Kendaraan sedang disewa", "Plat nomor sudah terdaftar" |
| 500 Internal Server Error | Kesalahan tak terduga di server | "Terjadi kesalahan pada server" |

Di halaman web, pesan error tampil berwarna merah, dan pesan sukses berwarna hijau. Jika server tidak bisa dihubungi, tampil "Gagal terhubung ke server".

## 8. Database

SQLite menyimpan data di file `rental.db`. Tabel dibuat otomatis saat aplikasi pertama kali berjalan, lengkap dengan 5 kendaraan awal.

| Tabel | Isi |
|---|---|
| `kendaraan` | id, jenis, nama, plat, tarif_per_hari, kapasitas, tersedia, penyewa |
| `transaksi` | id, kendaraan_id, kendaraan_nama, penyewa, no_hp, hari, total, tanggal, status |

Query memakai tanda `?` (parameterized query) untuk mencegah SQL injection.

## 9. Cara Menggunakan Web

1. Buka http://localhost:5000
2. **Mencari**: ketik di kolom pencarian atau pilih filter jenis dan status.
3. **Menyewa**: di Form Sewa pilih kendaraan, isi nama, nomor HP, dan jumlah hari, lalu klik **Sewa Sekarang**. Total biaya tampil pada pesan hijau.
4. **Mengembalikan**: klik **Kembalikan** pada kendaraan yang berstatus Disewa.
5. **Mengelola data**: isi form Tambah Kendaraan, atau klik **Ubah** dan **Hapus** pada kartu kendaraan.
6. **Riwayat**: lihat tabel di bagian bawah halaman.

## 10. Cara Menjalankan

### Prasyarat
- Python 3.10 atau lebih baru
- (Opsional) Docker Desktop

### A. Tanpa Docker
```bash
# 1. Pasang library
pip install -r requirements.txt

# 2. Jalankan aplikasi
python app.py
```
Di Windows bisa memakai `py app.py`. Buka http://localhost:5000

### B. Dengan Docker
```bash
# 1. Bangun image
docker build -t rental-kendaraan .

# 2. Jalankan container
docker run -p 5000:5000 rental-kendaraan
```
Buka http://localhost:5000

### C. Dengan Docker Compose (data tersimpan di folder `data`)
```bash
docker compose up --build
```
Buka http://localhost:5000. Hentikan dengan `Ctrl + C`, lalu `docker compose down`.

### Mengembalikan data ke awal
Hentikan aplikasi, hapus file `rental.db` (atau folder `data`), lalu jalankan lagi.

## 11. Penjelasan Dockerfile

| Baris | Fungsi |
|---|---|
| `FROM python:3.12-slim` | Gambar dasar berisi Python versi ringan |
| `WORKDIR /app` | Folder kerja di dalam container |
| `COPY requirements.txt .` dan `RUN pip install ...` | Memasang library (dipisah agar build berikutnya lebih cepat) |
| `COPY . .` | Menyalin seluruh kode ke container |
| `ENV DB_PATH=/app/data/rental.db` | Lokasi file database di dalam container |
| `EXPOSE 5000` | Port yang dipakai aplikasi |
| `CMD ["python", "app.py"]` | Perintah yang dijalankan saat container menyala |

## 12. Pemecahan Masalah

| Masalah | Solusi |
|---|---|
| `pip` atau `python` tidak dikenali | Pasang Python dan centang "Add Python to PATH". Di Windows coba `py` |
| "Gagal terhubung ke server" | Server belum berjalan. Jalankan `python app.py` |
| `port is already allocated` atau `Address already in use` | Port 5000 dipakai program lain. Hentikan server atau container yang masih berjalan |
| `docker is not recognized` | Pasang Docker Desktop, lalu restart terminal |
| `error during connect` | Buka Docker Desktop dan tunggu sampai siap |
| Tampilan tanpa warna | Tekan `Ctrl + F5` untuk memuat ulang |
