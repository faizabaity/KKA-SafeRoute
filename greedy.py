"""greedy.py: Greedy Best-First Search (PIC: Anggota 4).

Ide: hanya melihat h(n), jarak perkiraan ke tujuan, dan mengabaikan biaya yang sudah dikeluarkan.
Cepat, tetapi tidak menjamin rute optimal dan bisa tertipu jebakan berbentuk U (skenario S4).
"""
from heapq import heappop, heappush

from cost import step_cost
from search_common import heuristic, make_result, reconstruct_path


def greedy(grid, start, event="normal"):
    """Cari rute ke titik kumpul dengan selalu mengambil kotak yang tampak paling dekat."""
    # TODO: mirip astar.py, tetapi prioritas heap hanya heuristic(kotak, grid.goals).
    #       Cukup simpan kotak yang sudah dilihat (tanpa memperbarui g_cost).
    #       Tetap hitung total biaya lewat make_result agar perbandingannya adil.
    raise NotImplementedError("Greedy belum diimplementasi")
