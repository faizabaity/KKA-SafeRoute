"""grid.py: model peta SafeRoute (PIC: Anggota 2).

Satu model peta: grid, setiap kotak adalah simpul graf.

Simbol peta (di scenarios.json):
    #  dinding (tidak bisa dilewati)
    .  lantai
    G  kaca (dipakai untuk penalti gempa)
    E  titik kumpul (tujuan evakuasi)

Kondisi kotak yang ditandai pengguna disimpan terpisah di `Grid.marks`:
    "bahaya"     boleh dilewati, tetapi mahal
    "terblokir"  tidak bisa dilewati
    (kotak tanpa tanda dianggap aman)

Koordinat selalu (baris, kolom), dihitung dari 0 di pojok kiri atas.
"""
import json
from pathlib import Path

WALL, FLOOR, GLASS, EXIT = "#", ".", "G", "E"
BAHAYA, TERBLOKIR = "bahaya", "terblokir"

# Urutan tetangga dibuat tetap agar hasil selalu sama (penting untuk tie-break).
ARAH = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # atas, kanan, bawah, kiri

SCENARIOS_PATH = Path(__file__).with_name("scenarios.json")


class Grid:
    def __init__(self, rows, marks=None):
        """rows: daftar string, satu string per baris peta. marks: {(r, c): kondisi}."""
        assert rows, "Peta tidak boleh kosong"
        assert len({len(r) for r in rows}) == 1, "Semua baris peta harus sama panjang"
        self.rows = list(rows)
        self.height = len(rows)
        self.width = len(rows[0])
        self.marks = dict(marks or {})
        self.goals = [(r, c) for r in range(self.height)
                      for c in range(self.width) if rows[r][c] == EXIT]

    def tile(self, cell):
        r, c = cell
        return self.rows[r][c]

    def in_bounds(self, cell):
        r, c = cell
        return 0 <= r < self.height and 0 <= c < self.width

    def is_passable(self, cell):
        """True jika kotak ada di dalam peta, bukan dinding, dan tidak terblokir."""
        return (self.in_bounds(cell)
                and self.tile(cell) not in (WALL, GLASS)
                and self.marks.get(cell) != TERBLOKIR)

    def neighbors(self, cell):
        """Tetangga 4 arah yang bisa dilewati, urutan: atas, kanan, bawah, kiri."""
        r, c = cell
        hasil = []
        for dr, dc in ARAH:
            nb = (r + dr, c + dc)
            if self.is_passable(nb):
                hasil.append(nb)
        return hasil

    def near_glass(self, cell):
        """True jika kotak itu sendiri atau salah satu dari 8 kotak sekitarnya adalah kaca."""
        r, c = cell
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nb = (r + dr, c + dc)
                if self.in_bounds(nb) and self.tile(nb) == GLASS:
                    return True
        return False

    def mark(self, cell, kondisi):
        """Tandai kotak. kondisi: BAHAYA, TERBLOKIR, atau None untuk menghapus tanda (aman)."""
        # TODO (opsional): tolak penandaan pada dinding.
        if kondisi is None:
            self.marks.pop(cell, None)
        else:
            self.marks[cell] = kondisi


def load_scenarios(path=SCENARIOS_PATH):
    """Baca scenarios.json menjadi dict {id: data skenario}."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def grid_from_scenario(sc, include_susulan=False):
    """Buat Grid dari satu skenario.

    include_susulan=True menambahkan blokade susulan (dipakai skenario S6: rute ulang).
    """
    marks = {}
    for kondisi, daftar in sc.get("tanda", {}).items():
        for r, c in daftar:
            marks[(r, c)] = kondisi
    if include_susulan:
        for kondisi, daftar in sc.get("tanda_susulan", {}).items():
            for r, c in daftar:
                marks[(r, c)] = kondisi
    return Grid(sc["map"], marks)
