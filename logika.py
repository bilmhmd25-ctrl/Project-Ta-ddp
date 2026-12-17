# logika.py
# Pengembang Logika: Muhammad Nabil (0110226018)

# =====================================================================
# 1. CLASS TRANSAKSI & INHERITANCE (PEMASUKAN / PENGELUARAN)
# =====================================================================
class Transaksi:
    """Class induk (Parent Class) untuk merepresentasikan transaksi kas."""
    def __init__(self, tanggal, nominal, keterangan):
        if nominal <= 0:
            raise ValueError("Nominal transaksi harus lebih dari Rp0.")
        self.tanggal = tanggal
        self.nominal = float(nominal)
        self.keterangan = keterangan
        self.jenis = "Umum"

    def to_dict(self):
        """Mengubah objek transaksi menjadi dictionary agar mudah disimpan/ditampilkan."""
        return {
            "tanggal": self.tanggal,
            "jenis": self.jenis,
            "nominal": self.nominal,
            "keterangan": self.keterangan
        }


class Pemasukan(Transaksi):
    """Class turunan (Child Class) khusus untuk transaksi kas masuk."""
    def __init__(self, tanggal, nominal, keterangan):
        super().__init__(tanggal, nominal, keterangan)
        self.jenis = "Pemasukan"

    def efek_saldo(self):
        return self.nominal


class Pengeluaran(Transaksi):
    """Class turunan (Child Class) khusus untuk transaksi kas keluar."""
    def __init__(self, tanggal, nominal, keterangan):
        super().__init__(tanggal, nominal, keterangan)
        self.jenis = "Pengeluaran"

    def efek_saldo(self):
        return -self.nominal


# =====================================================================
# 2. LOGIKA PERHITUNGAN SALDO & ARUS KAS (TERMASUK FUNGSI REKURSIF)
# =====================================================================
def hitung_saldo(daftar_transaksi):
    """
    Menghitung total pemasukan, total pengeluaran, dan saldo akhir.
    Parameter:
        daftar_transaksi (list of dict): Kumpulan data transaksi kas.
    Return:
        dict: Berisi 'total_pemasukan', 'total_pengeluaran', dan 'saldo_akhir'.
    """
    total_pemasukan = 0.0
    total_pengeluaran = 0.0

    for trx in daftar_transaksi:
        jenis = trx.get("jenis", "").lower()
        nominal = float(trx.get("nominal", 0))

        if jenis == "pemasukan":
            total_pemasukan += nominal
        elif jenis == "pengeluaran":
            total_pengeluaran += nominal

    saldo_akhir = total_pemasukan - total_pengeluaran

    return {
        "total_pemasukan": total_pemasukan,
        "total_pengeluaran": total_pengeluaran,
        "saldo_akhir": saldo_akhir
    }


def hitung_saldo_kumulatif_rekursif(daftar_transaksi, indeks=0, saldo_berjalan=0.0):
    """
    Menghitung daftar saldo berjalan secara kumulatif menggunakan REKURSI
    (Sesuai rancangan Fitur 5 pada Bab II Proposal).
    """
    # Base case: jika sudah mencapai akhir daftar transaksi
    if indeks >= len(daftar_transaksi):
        return []

    trx = daftar_transaksi[indeks]
    nominal = float(trx.get("nominal", 0))

    if trx.get("jenis", "").lower() == "pemasukan":
        saldo_baru = saldo_berjalan + nominal
    else:
        saldo_baru = saldo_berjalan - nominal

    # Salin data transaksi dan tambahkan kolom saldo_kumulatif
    item_rekap = dict(trx)
    item_rekap["saldo_kumulatif"] = saldo_baru

    # Recursive call untuk indeks berikutnya
    return [item_rekap] + hitung_saldo_kumulatif_rekursif(
        daftar_transaksi, indeks + 1, saldo_baru
    )


# =====================================================================
# 3. LOGIKA PEMBAYARAN & REKAPITULASI STATUS IURAN ANGGOTA
# =====================================================================
def verifikasi_pembayaran(daftar_pembayaran, id_pembayaran, status_baru):
    """
    Mengubah status pembayaran anggota oleh Bendahara ('terverifikasi' / 'ditolak').
    """
    status_valid = ["menunggu", "terverifikasi", "ditolak"]
    if status_baru.lower() not in status_valid:
        raise ValueError("Status harus berupa: menunggu, terverifikasi, atau ditolak.")

    for bayar in daftar_pembayaran:
        if bayar.get("id") == id_pembayaran:
            bayar["status"] = status_baru.lower()
            return True
    return False


def cek_status_iuran(daftar_anggota, daftar_pembayaran, target_iuran_per_periode, jumlah_periode=1):
    """
    Merekapitulasi status iuran setiap anggota dan menghitung persentase kepatuhan.
    Hanya menghitung pembayaran yang sudah berstatus 'terverifikasi'.
    """
    total_tagihan_wajib = float(target_iuran_per_periode) * int(jumlah_periode)
    hasil_rekap = []
    jumlah_lunas = 0

    for anggota in daftar_anggota:
        nim = anggota.get("nim")
        nama = anggota.get("nama")

        # Hitung total nominal bayar yang sudah terverifikasi untuk anggota ini
        total_dibayar = 0.0
        for bayar in daftar_pembayaran:
            if bayar.get("nim") == nim and bayar.get("status", "").lower() == "terverifikasi":
                total_dibayar += float(bayar.get("nominal", 0))

        # Tentukan status lunas / menunggak dan nilai tunggakan
        if total_dibayar >= total_tagihan_wajib:
            status = "Lunas"
            tunggakan = 0.0
            jumlah_lunas += 1
        else:
            status = "Menunggak"
            tunggakan = total_tagihan_wajib - total_dibayar

        hasil_rekap.append({
            "nim": nim,
            "nama": nama,
            "total_tagihan": total_tagihan_wajib,
            "total_dibayar": total_dibayar,
            "tunggakan": tunggakan,
            "status": status
        })

    # Hitung persentase kepatuhan anggota
    total_anggota = len(daftar_anggota)
    persentase_kepatuhan = (jumlah_lunas / total_anggota * 100) if total_anggota > 0 else 0.0

    return {
        "rekap_anggota": hasil_rekap,
        "jumlah_lunas": jumlah_lunas,
        "jumlah_menunggak": total_anggota - jumlah_lunas,
        "persentase_kepatuhan": round(persentase_kepatuhan, 2)
    }


def filter_transaksi_tanggal(daftar_transaksi, tanggal_mulai, tanggal_akhir):
    """
    Menyaring transaksi berdasarkan rentang tanggal (format YYYY-MM-DD) untuk laporan CSV.
    """
    hasil = []
    for trx in daftar_transaksi:
        tgl = trx.get("tanggal", "")
        if tanggal_mulai <= tgl <= tanggal_akhir:
            hasil.append(trx)
    return hasil