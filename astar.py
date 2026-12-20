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
    """Cari rute berbiaya terkecil dari `start` ke titik kumpul terdekat. Kembalikan SearchResult.

    Heap berisi (f, urutan_masuk, kotak) dengan f = g + h. Kotak dengan f terkecil diambil lebih dulu.
    Tujuan diuji saat kotak diambil, dan entri usang (g lebih besar dari g_cost) dilewati.
    """
     # TODO 1: titik awal harus bisa dilewati
    if not grid.is_passable(start):
        return make_result(grid, event, [], [])

    # TODO 2: siapkan struktur data
    goals = set(grid.goals)
    urutan = 0                                           # penghitung untuk tie-break
    open_list = [(heuristic(start, grid.goals), urutan, start)]
    g_cost = {start: 0}
    came_from = {start: None}
    explored = []

    # TODO 3: ambil kotak dengan f terkecil sampai tujuan ditemukan
    while open_list:
        f, _, cell = heappop(open_list)                 # a. f terkecil
        if cell in goals:                               # b. uji tujuan saat DIAMBIL
            return make_result(grid, event, reconstruct_path(came_from, cell), explored)
        if f - heuristic(cell, grid.goals) > g_cost[cell]:
            continue                                    # c. entri usang, sudah ada jalur lebih murah
        explored.append(cell)                           # d. kotak ini di-expand
        for nb in grid.neighbors(cell):                 # e. periksa tetangga
            g_baru = g_cost[cell] + step_cost(grid, nb, event)
            if nb not in g_cost or g_baru < g_cost[nb]:
                g_cost[nb] = g_baru
                came_from[nb] = cell
                urutan += 1
                heappush(open_list, (g_baru + heuristic(nb, grid.goals), urutan, nb))

    # TODO 4: open list habis, tidak ada rute
    return make_result(grid, event, [], explored)
