"""greedy.py: Greedy Best-First Search

Ide: hanya melihat h(n), jarak perkiraan ke tujuan, dan mengabaikan biaya yang sudah dikeluarkan.
Cepat, tetapi tidak menjamin rute optimal dan bisa tertipu jebakan berbentuk U (skenario S4).
"""
from heapq import heappop, heappush

from cost import step_cost
from search_common import heuristic, make_result, reconstruct_path


def greedy(grid, start, event="normal"):
    """Cari rute ke titik kumpul dengan selalu mengambil kotak yang tampak paling dekat.

    Heap berisi (h, urutan_masuk, kotak). Setiap kotak hanya dimasukkan sekali, tanpa
    memperbarui biaya. Total biaya rute tetap dihitung oleh make_result agar bisa dibandingkan.
    """
    if not grid.is_passable(start):
        return make_result(grid, event, [], [])
    
    goals = set(grid.goals)
    urutan = 0
    open_list = [(heuristic(start, grid.goals), urutan, start)] 
    came_from = {start: None} 
    explored = []

    while open_list:
        _, _, cell = heappop(open_list)
        if cell in goals:
            return make_result(grid, event, reconstruct_path(came_from, cell), explored)
        explored.append(cell)
        for nb in grid.neighbors(cell):
            if nb not in came_from:
                came_from[nb] = cell
                urutan += 1
                heappush(open_list, (heuristic(nb, grid.goals), urutan, nb))
                
    return make_result(grid, event, [], explored)