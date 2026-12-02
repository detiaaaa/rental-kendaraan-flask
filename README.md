# Rental Kendaraan

Aplikasi web untuk menyewa mobil dan motor.
Dibuat dengan Python (Flask), REST API (JSON), database SQLite, dan Docker.

## Identitas Mahasiswa
- Nama  : (isi nama)
- NIM   : (isi NIM)
- Kelas : (isi kelas)

## Tautan
- Repositori GitHub : (isi link repo)
- Video Tutorial    : (isi link Google Drive)

## Fitur
- Melihat daftar kendaraan dan statusnya
- Mencari dan memfilter kendaraan (nama, plat, jenis, status)
- Menambah, mengubah, dan menghapus kendaraan
- Menyewa kendaraan (total biaya dihitung otomatis)
- Mengembalikan kendaraan
- Riwayat transaksi sewa
- Data tersimpan permanen di database SQLite

## Konsep yang Diterapkan
- **OOP**: Inheritance (`Mobil` dan `Motor` mewarisi `Kendaraan`), Encapsulation (atribut privat + property), Polymorphism (`hitung_biaya()`)
- **REST API**: format JSON, status code 200, 201, 400, 404, 405, 409, 500
- **Error handling**: try-except dan validasi input
- **Database**: SQLite dengan parameterized query
- **Docker**: Dockerfile dan docker-compose

## Struktur Proyek
```
rental-kendaraan/
├── app.py              # Flask dan endpoint API
├── database.py         # Akses database SQLite
├── models.py           # Class Kendaraan, Mobil, Motor, Pelanggan, Transaksi
├── templates/index.html
├── static/style.css
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Endpoint API
| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/api/kendaraan` | Daftar kendaraan (opsional `?cari=`, `?jenis=`, `?status=`) |
| GET | `/api/kendaraan/<id>` | Detail satu kendaraan |
| POST | `/api/kendaraan` | Tambah kendaraan |
| PUT | `/api/kendaraan/<id>` | Ubah kendaraan |
| DELETE | `/api/kendaraan/<id>` | Hapus kendaraan |
| POST | `/api/sewa` | Sewa kendaraan |
| POST | `/api/kembali/<id>` | Kembalikan kendaraan |
| GET | `/api/transaksi` | Riwayat transaksi |

## Cara Menjalankan

### Tanpa Docker
```bash
pip install -r requirements.txt
python app.py
```
Buka http://localhost:5000

### Dengan Docker
```bash
docker build -t rental-kendaraan .
docker run -p 5000:5000 rental-kendaraan
```
Buka http://localhost:5000

### Dengan Docker Compose (data tersimpan di folder `data`)
```bash
docker compose up --build
```
Buka http://localhost:5000