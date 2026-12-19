"""search_common.py: bagian yang dipakai bersama oleh keempat algoritma.

KONTRAK API (semua algoritma harus mengikutinya):

    hasil = nama_algoritma(grid, start, event="normal")  ->  SearchResult

    grid   : objek Grid (lihat grid.py). Titik kumpul ada di grid.goals.
    start  : tuple (baris, kolom)
    event  : "normal" | "kebakaran" | "gempa"

Kalau tidak ada rute, kembalikan SearchResult dengan found=False (jangan raise error).
"""
from dataclasses import dataclass, field

from cost import MIN_STEP_COST, step_cost
from grid import BAHAYA


@dataclass
class SearchResult:
    found: bool
    path: list = field(default_factory=list)        # [(r, c), ...] dari start sampai titik kumpul
    total_cost: float = 0.0                          # biaya rute, tidak termasuk kotak awal
    hazard_cells: int = 0                            # jumlah kotak bahaya yang dilewati (informasi)
    explored: list = field(default_factory=list)     # kotak yang di-expand, berurutan (untuk digambar)
    runtime_ms: float = 0.0                          # diisi oleh benchmark.py

    @property
    def expanded(self):
        """Jumlah kotak yang diperiksa (expanded)."""
        return len(self.explored)

    @property
    def path_length(self):
        """Panjang jalur = jumlah langkah."""
        return max(len(self.path) - 1, 0)


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def heuristic(cell, goals):
    """h(n): jarak Manhattan ke titik kumpul TERDEKAT, dikali biaya langkah minimum."""
    return min(manhattan(cell, g) for g in goals) * MIN_STEP_COST


def reconstruct_path(came_from, goal):
    """Susun jalur dari start ke goal. came_from: {kotak: kotak_sebelumnya}, start bernilai None."""
    path = []
    cell = goal
    while cell is not None:
        path.append(cell)
        cell = came_from[cell]
    path.reverse()
    return path


def make_result(grid, event, path, explored):
    """Bungkus hasil pencarian. Biaya dan jumlah bahaya dihitung dengan cara yang SAMA untuk semua algoritma."""
    if not path:
        return SearchResult(found=False, explored=list(explored))
    total = sum(step_cost(grid, cell, event) for cell in path[1:])
    bahaya = sum(1 for cell in path[1:] if grid.marks.get(cell) == BAHAYA)
    return SearchResult(found=True, path=list(path), total_cost=total,
                        hazard_cells=bahaya, explored=list(explored))
