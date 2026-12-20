"""dijkstra.py: algoritma Dijkstra 

Ide: seperti A*, tetapi hanya memakai g(n), tanpa heuristik. Mengambil kotak dengan total biaya
terkecil dari start. Hasilnya optimal, tetapi biasanya memeriksa lebih banyak kotak daripada A*.
Dijkstra sama dengan A* dengan h(n) = 0.
"""
from heapq import heappop, heappush
from cost import step_cost
from search_common import make_result, reconstruct_path

def dijkstra(grid, start, event="normal"):
    """Cari rute berbiaya terkecil dari `start` ke titik kumpul terdekat. Kembalikan SearchResult.

    Heap berisi (g, urutan_masuk, kotak). Kotak dengan g terkecil diambil lebih dulu.
    Tujuan diuji saat kotak diambil, dan entri usang (g lebih besar dari g_cost) dilewati.
    """
    if not grid.is_passable(start):
        return make_result(grid, event, [], [])
    
    goals = set(grid.goals)
    urutan = 0
    open_list = [(0, urutan, start)]
    g_cost = {start: 0}
    came_from = {start: None}
    explored = []

    while open_list:
        g, _, cell = heappop(open_list)
        if cell in goals:
            return make_result(grid, event, reconstruct_path(came_from, cell), explored)
        if g > g_cost[cell]:
            continue
        explored.append(cell)
        for nb in grid.neighbors(cell):
            g_baru = g + step_cost(grid, nb, event)
            if nb not in g_cost or g_baru < g_cost[nb]:
                g_cost[nb] = g_baru
                came_from[nb] = cell
                urutan += 1
                heappush(open_list, (g_baru, urutan, nb))

    return make_result(grid, event, [], explored)