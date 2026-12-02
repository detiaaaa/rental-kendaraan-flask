# Gambar dasar Python versi ringan
FROM python:3.12-slim

# Folder kerja di dalam container
WORKDIR /app

# Salin requirements dulu agar proses build bisa di-cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin seluruh kode aplikasi
COPY . .

# Lokasi file database di dalam container
ENV DB_PATH=/app/data/rental.db

# Port yang dipakai aplikasi
EXPOSE 5000

# Perintah menjalankan aplikasi
CMD ["python", "app.py"]