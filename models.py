from datetime import datetime


class Kendaraan:
    """Class induk untuk semua kendaraan."""

    def __init__(self, id, nama, plat, tarif_per_hari):
        # Atribut diawali "_" = privat (Encapsulation)
        self._id = id
        self._nama = nama
        self._plat = plat
        self._tarif_per_hari = tarif_per_hari
        self._tersedia = True
        self._penyewa = None

    # Getter (Encapsulation): data dibaca lewat property
    @property
    def id(self):
        return self._id

    @property
    def nama(self):
        return self._nama

    @property
    def plat(self):
        return self._plat

    @property
    def tarif_per_hari(self):
        return self._tarif_per_hari

    @property
    def tersedia(self):
        return self._tersedia

    @property
    def penyewa(self):
        return self._penyewa

    def jenis(self):
        return "Kendaraan"

    def hitung_biaya(self, hari):
        return self._tarif_per_hari * hari

    def ubah_data(self, nama, plat, tarif_per_hari):
        self._nama = nama
        self._plat = plat
        self._tarif_per_hari = tarif_per_hari

    def sewa(self, penyewa):
        if not self._tersedia:
            raise ValueError("Kendaraan sedang disewa")
        self._tersedia = False
        self._penyewa = penyewa

    def kembalikan(self):
        if self._tersedia:
            raise ValueError("Kendaraan ini tidak sedang disewa")
        self._tersedia = True
        self._penyewa = None

    def to_dict(self):
        return {
            "id": self._id,
            "jenis": self.jenis(),
            "nama": self._nama,
            "plat": self._plat,
            "tarif_per_hari": self._tarif_per_hari,
            "tersedia": self._tersedia,
            "penyewa": self._penyewa,
        }


class Mobil(Kendaraan):
    """Inheritance: Mobil mewarisi Kendaraan."""

    def __init__(self, id, nama, plat, tarif_per_hari, kapasitas):
        super().__init__(id, nama, plat, tarif_per_hari)
        self._kapasitas = kapasitas

    def jenis(self):
        return "Mobil"

    # Polymorphism: cara hitung biaya berbeda dari induknya
    def hitung_biaya(self, hari):
        total = super().hitung_biaya(hari)
        if hari >= 7:  # diskon 10% untuk sewa 7 hari atau lebih
            total = total * 0.9
        return int(total)

    def to_dict(self):
        data = super().to_dict()
        data["kapasitas"] = self._kapasitas
        return data


class Motor(Kendaraan):
    """Inheritance: Motor mewarisi Kendaraan."""

    BIAYA_HELM = 10000  # biaya tetap sewa helm

    def jenis(self):
        return "Motor"

    # Polymorphism: motor ditambah biaya helm
    def hitung_biaya(self, hari):
        return super().hitung_biaya(hari) + self.BIAYA_HELM


class Pelanggan:
    """Data penyewa."""

    def __init__(self, nama, no_hp):
        self._nama = nama
        self._no_hp = no_hp

    @property
    def nama(self):
        return self._nama

    @property
    def no_hp(self):
        return self._no_hp

    def to_dict(self):
        return {"nama": self._nama, "no_hp": self._no_hp}


class Transaksi:
    """Riwayat satu kali penyewaan."""

    def __init__(self, id, kendaraan, pelanggan, hari, total):
        self._id = id
        self._kendaraan = kendaraan
        self._pelanggan = pelanggan
        self._hari = hari
        self._total = total
        self._tanggal = datetime.now()
        self._status = "berjalan"

    @property
    def id(self):
        return self._id

    @property
    def kendaraan(self):
        return self._kendaraan

    @property
    def status(self):
        return self._status

    def selesai(self):
        self._status = "selesai"

    def to_dict(self):
        return {
            "id": self._id,
            "kendaraan": self._kendaraan.nama,
            "pelanggan": self._pelanggan.to_dict(),
            "hari": self._hari,
            "total_biaya": self._total,
            "tanggal": self._tanggal.strftime("%d-%m-%Y %H:%M"),
            "status": self._status,
        }