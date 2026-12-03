"""
PAM Kelompok 5 - Lampu Lalu Lintas Adaptif Berbasis AI
Representasi : Frame State_Jalur (Laporan Tugas 2)
Penalaran    : Production Rules IF-THEN + Forward Chaining (Laporan Tugas 2)
Alur sistem  : video -> deteksi -> hitung -> kepadatan -> prioritas -> durasi -> loop (Tugas 1 & 3)
Pengujian    : metrik + skenario (Tugas 4 no. 1)
Privasi      : program hanya menyimpan hasil hitungan, bukan video/identitas pengguna jalan (Tugas 1 E.3)
Jalankan     : python pam_lampu_lalu_lintas.py   (tanpa library tambahan)
"""
import random
import time
from dataclasses import dataclass, field

# ============ 1. KONFIGURASI (mudah diubah & dijelaskan) ============
BOBOT = {"mobil": 2, "motor": 1, "bus": 4, "truk": 4}   # bobot per jenis kendaraan (Tugas 2 bagian C)
BATAS_SEPI, BATAS_SEDANG = 10, 20                        # threshold sesuai Rule 1-3 (Tugas 2)
KUNING = 3                                               # detik lampu kuning sebelum merah (Tugas 3 output)
ARAH = {"A": "Utara", "B": "Selatan", "C": "Timur", "D": "Barat"}


# ============ 2. FRAME: State_Jalur (slot = atribut, filler = nilai) ============
@dataclass
class StateJalur:
    ID_Jalur: str
    Jumlah_Kendaraan: int                 # hasil Object Detection
    Bobot_Total: int                      # estimasi kepadatan berbobot (mewakili ukuran jenis kendaraan)
    Kategori_Kepadatan: str = None        # Sepi / Sedang / Padat
    Status_Prioritas: str = None          # Normal / Tinggi
    Durasi_Lampu_Hijau: int = None        # 15 / 30 / 60 detik
    Jejak: list = field(default_factory=list)   # rule yang aktif (transparansi)


# ============ 3. BASIS ATURAN: (nama, kondisi IF, (slot, nilai) THEN) ============
RULES = [
    ("Rule 1", lambda f: f.Bobot_Total <= BATAS_SEPI,                      ("Kategori_Kepadatan", "Sepi")),
    ("Rule 2", lambda f: BATAS_SEPI < f.Bobot_Total <= BATAS_SEDANG,       ("Kategori_Kepadatan", "Sedang")),
    ("Rule 3", lambda f: f.Bobot_Total > BATAS_SEDANG,                     ("Kategori_Kepadatan", "Padat")),
    ("Rule 4", lambda f: f.Kategori_Kepadatan == "Padat",                  ("Status_Prioritas", "Tinggi")),
    ("Rule 5", lambda f: f.Kategori_Kepadatan not in (None, "Padat"),      ("Status_Prioritas", "Normal")),
    ("Rule 6", lambda f: f.Status_Prioritas == "Tinggi",                   ("Durasi_Lampu_Hijau", 60)),
    ("Rule 7", lambda f: f.Status_Prioritas == "Normal" and f.Kategori_Kepadatan == "Sedang",
                                                                           ("Durasi_Lampu_Hijau", 30)),
    ("Rule 8", lambda f: f.Status_Prioritas == "Normal" and f.Kategori_Kepadatan == "Sepi",
                                                                           ("Durasi_Lampu_Hijau", 15)),
]


def forward_chaining(f):
    """Ulangi: cari rule yang kondisinya benar & slot-nya masih kosong, isi slot. Berhenti jika tak ada perubahan."""
    berubah = True
    while berubah:
        berubah = False
        for nama, kondisi, (slot, nilai) in RULES:
            if getattr(f, slot) is None and kondisi(f):
                setattr(f, slot, nilai)
                f.Jejak.append(f"{nama}: {slot} = {nilai}")
                berubah = True
    return f


# ============ 4. PIPELINE SISTEM ============
def deteksi_dan_hitung(id_jalur, kendaraan):
    """Simulasi hasil deteksi kamera: dict {jenis: jumlah} -> frame terisi data."""
    jumlah = sum(kendaraan.values())
    bobot = sum(BOBOT[j] * n for j, n in kendaraan.items())
    return StateJalur(id_jalur, jumlah, bobot)


def proses(data):
    """Deteksi -> hitung -> kepadatan -> prioritas -> durasi untuk semua jalur."""
    return [forward_chaining(deteksi_dan_hitung(i, k)) for i, k in data.items()]


def pilih_jalur(frames, sedang_hijau=None):
    """Jalur dengan bobot tertinggi (selain yang sedang hijau) mendapat giliran berikutnya."""
    return max((f for f in frames if f.ID_Jalur != sedang_hijau), key=lambda f: f.Bobot_Total)


def tampil(frames, data, status):
    """Tabel kondisi; status = {id_jalur: teks lampu}, default Merah."""
    print(f"{'Jalur':<13}{'Jumlah & Jenis':<26}{'Bobot':>6}  {'Kepadatan':<10}{'Status Lampu'}")
    for f in frames:
        rincian = ", ".join(f"{n} {j}" for j, n in data[f.ID_Jalur].items() if n)
        print(f"{f.ID_Jalur} ({ARAH[f.ID_Jalur]})".ljust(13) + f"{rincian:<26}{f.Bobot_Total:>6}  "
              f"{f.Kategori_Kepadatan:<10}{status.get(f.ID_Jalur, 'Merah')}")


def output_sistem(frames, terpilih):
    """Empat output sistem menurut Laporan Tugas 1."""
    print("Output sistem:")
    print("  Jumlah kendaraan  :", {ARAH[f.ID_Jalur]: f.Jumlah_Kendaraan for f in frames})
    print("  Tingkat kepadatan :", {ARAH[f.ID_Jalur]: f.Kategori_Kepadatan for f in frames})
    print(f"  Jalur prioritas   : {ARAH[terpilih.ID_Jalur]} (jalur {terpilih.ID_Jalur})")
    print(f"  Durasi lampu hijau: {terpilih.Durasi_Lampu_Hijau} detik")


# ============ 5. DEMO 1: CONTOH FORWARD CHAINING (Laporan Tugas 2: Utara = 25 kendaraan) ============
def demo_contoh():
    print("=== DEMO 1: Contoh forward chaining jalur Utara = 25 kendaraan ===")
    f = forward_chaining(deteksi_dan_hitung("A", {"motor": 25}))
    print("1. Input data      : kamera menghitung 25 kendaraan di jalur Utara")
    print("2. Evaluasi aturan :")
    for j in f.Jejak:
        print("  ", j)
    print(f"3. Eksekusi output : controller aktifkan hijau jalur Utara {f.Durasi_Lampu_Hijau} detik, jalur lain merah")


# ============ 6. DEMO 2: SIMULASI PERSIMPANGAN (Laporan Tugas 2 bagian C) ============
def demo_persimpangan():
    print("\n=== DEMO 2: Simulasi persimpangan empat arah ===")
    data = {
        "A": {"mobil": 8, "motor": 6, "bus": 1},
        "B": {"mobil": 5, "motor": 7, "bus": 1},
        "C": {"mobil": 2, "motor": 3, "truk": 0},
        "D": {"mobil": 1, "motor": 1, "bus": 0},
    }
    frames = proses(data)
    t = pilih_jalur(frames, "B")
    print("Saat pengamatan:")
    tampil(frames, data, {"B": "Hijau (sisa 5 dtk)", t.ID_Jalur: "Merah (siap-siap hijau)"})
    print(f"\nWaktu B habis: kuning {KUNING} dtk -> merah. Sistem membuka Knowledge Base:")
    print(f"-> Jalur {t.ID_Jalur} ({ARAH[t.ID_Jalur]}) {t.Kategori_Kepadatan}, bobot tertinggi = {t.Bobot_Total}")
    print("   dipilih (urutan tetap akan memberi giliran ke D, tetapi D berstatus Sepi).")
    print("Setelah pergantian:")
    tampil(frames, data, {t.ID_Jalur: f"Hijau ({t.Durasi_Lampu_Hijau} dtk)"})
    print()
    output_sistem(frames, t)


# ============ 7. DEMO 3: LOOP REAL-TIME (Laporan Tugas 3 bagian D) ============
def acak_lalu_lintas():
    return {i: {"mobil": random.randint(0, 8), "motor": random.randint(0, 12), "bus": random.randint(0, 2)}
            for i in ARAH}


def demo_loop(siklus=5):
    print("\n=== DEMO 3: Loop real-time (input -> proses -> output -> ulang) ===")
    random.seed(7)
    hijau, tunggu = None, {i: 0 for i in ARAH}
    for s in range(1, siklus + 1):
        frames = proses(acak_lalu_lintas())
        t = pilih_jalur(frames, hijau)
        hijau = t.ID_Jalur
        for i in tunggu:
            tunggu[i] = 0 if i == hijau else tunggu[i] + 1
        status = ", ".join(f"{f.ID_Jalur}:{f.Kategori_Kepadatan}({f.Bobot_Total})" for f in frames)
        print(f"Siklus {s}: {status} -> HIJAU {ARAH[hijau]} {t.Durasi_Lampu_Hijau} dtk -> kuning {KUNING} dtk -> merah")
    print(f"Siklus menunggu per jalur (cek starvation): {tunggu}")


# ============ 8. PENGUJIAN (Tugas 4 no. 1): skenario + metrik ============
def motor(**bobot):  # bantu: bobot langsung lewat jumlah motor (bobot 1)
    return {i: {"motor": n} for i, n in bobot.items()}


# (nama, data, jalur sedang hijau, kategori diharapkan, jalur terpilih diharapkan, durasi diharapkan)
SKENARIO = [
    ("S1 Semua sepi",         motor(A=3, B=5, C=2, D=8),     None, "Sepi Sepi Sepi Sepi".split(),       "D", 15),
    ("S2 Satu jalur padat",   motor(A=25, B=8, C=12, D=4),   None, "Padat Sepi Sedang Sepi".split(),    "A", 60),
    ("S3 Semua padat",        motor(A=28, B=40, C=26, D=35), None, "Padat Padat Padat Padat".split(),   "B", 60),
    ("S4 Tepat di threshold", motor(A=10, B=11, C=20, D=21), None, "Sepi Sedang Sedang Padat".split(),  "D", 60),
    ("S5 Jalur kosong",       motor(A=0, B=0, C=15, D=0),    None, "Sepi Sepi Sedang Sepi".split(),     "C", 30),
    ("S6 Jalur hijau diskip", motor(A=40, B=5, C=20, D=3),   "A",  "Padat Sepi Sedang Sepi".split(),    "C", 30),
]


def evaluasi():
    print("\n=== PENGUJIAN: skenario & metrik ===")
    benar_kat = total_kat = benar_keputusan = ada_jejak = 0
    waktu = []
    for nama, data, hijau, kat_ok, jalur_ok, durasi_ok in SKENARIO:
        t0 = time.perf_counter()
        frames = proses(data)
        terpilih = pilih_jalur(frames, hijau)
        waktu.append((time.perf_counter() - t0) * 1000)

        kat_ok_semua = [f.Kategori_Kepadatan for f in frames] == kat_ok
        keputusan_ok = (terpilih.ID_Jalur, terpilih.Durasi_Lampu_Hijau) == (jalur_ok, durasi_ok)
        benar_kat += sum(f.Kategori_Kepadatan == k for f, k in zip(frames, kat_ok))
        total_kat += len(frames)
        benar_keputusan += keputusan_ok
        ada_jejak += all(len(f.Jejak) == 3 for f in frames)   # tiap jalur memicu 3 rule (kategori, prioritas, durasi)
        print(f"{nama:<24} kategori {'OK' if kat_ok_semua else 'GAGAL':<6} "
              f"keputusan {'OK' if keputusan_ok else 'GAGAL':<6} (jalur {terpilih.ID_Jalur}, {terpilih.Durasi_Lampu_Hijau} dtk)")

    n = len(SKENARIO)
    padat = proses(motor(A=25, B=8, C=12, D=4))[0].Durasi_Lampu_Hijau
    print("\nMetrik            Hasil")
    print(f"Akurasi kepadatan {benar_kat / total_kat:.0%}   (fungsional: klasifikasi sesuai rule)")
    print(f"Akurasi keputusan {benar_keputusan / n:.0%}   (fungsional/kognitif: jalur & durasi tepat)")
    print(f"Keterlacakan rule {ada_jejak / n:.0%}   (etika: transparansi keputusan)")
    print(f"Waktu proses      {sum(waktu) / n:.3f} ms/siklus   (kognitif: real-time)")
    print(f"Hijau jalur padat {padat} dtk adaptif vs 30 dtk tetap   (dampak: kurangi kemacetan, SDG 11)")


# ============ 9. MAIN ============
if __name__ == "__main__":
    demo_contoh()
    demo_persimpangan()
    demo_loop()
    evaluasi()