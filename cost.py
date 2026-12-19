"""cost.py: fungsi biaya SafeRoute (PIC: Anggota 2).

Satu angka yang diminimalkan: total biaya (gabungan jarak dan risiko).
Biaya = biaya MASUK ke sebuah kotak. Kotak awal tidak dihitung.

Angka di bawah harus sama dengan sheet Pengaturan di tracker.
"""
from grid import BAHAYA, TERBLOKIR

BIAYA_AMAN = 1
BIAYA_BAHAYA = 5
TAMBAHAN_KEBAKARAN = 2   # ditambahkan pada kotak bahaya saat kebakaran
TAMBAHAN_GEMPA = 3       # ditambahkan pada kotak dekat kaca saat gempa

EVENTS = ("normal", "kebakaran", "gempa")

# Biaya satu langkah TIDAK BOLEH lebih kecil dari ini. Heuristik Manhattan memakai angka ini,
# sehingga h(n) tidak pernah melebihi biaya sebenarnya (admissible).
MIN_STEP_COST = BIAYA_AMAN


def step_cost(grid, cell, event="normal"):
    """Biaya untuk melangkah MASUK ke `cell` pada jenis kejadian `event`."""
    kondisi = grid.marks.get(cell)
    if kondisi == TERBLOKIR:
        return float("inf")  # seharusnya tidak pernah dipanggil: kotak terblokir bukan tetangga

    biaya = BIAYA_BAHAYA if kondisi == BAHAYA else BIAYA_AMAN
    if event == "kebakaran" and kondisi == BAHAYA:
        biaya += TAMBAHAN_KEBAKARAN
    if event == "gempa" and grid.near_glass(cell):
        biaya += TAMBAHAN_GEMPA
    # TODO (opsional): aturan biaya tambahan lain jika tim sepakat, lalu update sheet Pengaturan.

    assert biaya >= MIN_STEP_COST, "Biaya langkah tidak boleh < MIN_STEP_COST (heuristik jadi tidak admissible)"
    return biaya
