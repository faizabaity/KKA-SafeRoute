"""astar.py: algoritma A* (PIC: Anggota 1).

Ide: A* mengambil kotak dengan f(n) = g(n) + h(n) terkecil.
    g(n): total biaya sebenarnya dari start sampai n (pakai step_cost)
    h(n): perkiraan biaya dari n ke titik kumpul terdekat (lihat heuristic() di search_common.py)
Karena h admissible (tidak pernah melebihi biaya sebenarnya), A* menjamin rute berbiaya terkecil.
"""
from heapq import heappop, heappush

from cost import step_cost
from search_common import heuristic, make_result, reconstruct_path


def astar(grid, start, event="normal"):
    """Cari rute berbiaya terkecil dari `start` ke titik kumpul terdekat. Kembalikan SearchResult."""
    # TODO 1. Jika start tidak bisa dilewati, kembalikan make_result(grid, event, [], []).
    # TODO 2. Siapkan:
    #           - open list: heap berisi (f, urutan_masuk, kotak). `urutan_masuk` adalah penghitung
    #             yang terus bertambah, dipakai sebagai tie-break agar hasil selalu sama.
    #           - g_cost = {start: 0}      biaya terbaik yang sudah diketahui ke tiap kotak
    #           - came_from = {start: None}
    #           - explored = []            kotak yang di-expand, berurutan
    # TODO 3. Selama open list tidak kosong:
    #           a. ambil kotak dengan f terkecil (heappop)
    #           b. jika kotak itu titik kumpul: return make_result(grid, event, reconstruct_path(...), explored)
    #           c. jika entri itu usang (g-nya lebih besar dari g_cost[kotak]), lewati saja
    #           d. tambahkan kotak ke explored
    #           e. untuk setiap tetangga: g_baru = g_cost[kotak] + step_cost(grid, tetangga, event)
    #              jika tetangga belum punya g_cost atau g_baru lebih kecil:
    #                  perbarui g_cost dan came_from, lalu heappush dengan f = g_baru + heuristic(tetangga, grid.goals)
    # TODO 4. Open list habis tanpa menemukan tujuan: return make_result(grid, event, [], explored)
    #
    # Jebakan umum:
    #   - Uji tujuan saat kotak DIAMBIL dari heap, bukan saat dimasukkan.
    #   - Jangan hitung kotak tujuan sebagai expanded (sama seperti di bfs.py).
    raise NotImplementedError("A* belum diimplementasi")
