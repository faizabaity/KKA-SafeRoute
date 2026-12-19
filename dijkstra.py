"""dijkstra.py: algoritma Dijkstra (PIC: Anggota 4).

Ide: seperti A*, tetapi hanya memakai g(n), tanpa heuristik. Mengambil kotak dengan total biaya
terkecil dari start. Hasilnya optimal, tetapi biasanya memeriksa lebih banyak kotak daripada A*.

Setelah selesai, perhatikan: Dijkstra sama dengan A* dengan h(n) = 0.
"""
from heapq import heappop, heappush

from cost import step_cost
from search_common import make_result, reconstruct_path


def dijkstra(grid, start, event="normal"):
    """Cari rute berbiaya terkecil dari `start` ke titik kumpul terdekat. Kembalikan SearchResult."""
    # TODO: ikuti langkah yang sama dengan astar.py, tetapi prioritas heap hanya g (tanpa heuristic).
    #       Cara paling mudah belajar: tulis sendiri dulu, baru bandingkan dengan astar.py.
    raise NotImplementedError("Dijkstra belum diimplementasi")
