"""bfs.py: Breadth-First Search (PIC: Anggota 1). CONTOH LENGKAP, pelajari polanya.

BFS memeriksa kotak per lapisan jarak (antrean FIFO). Hasilnya jalur dengan LANGKAH paling sedikit,
tetapi BFS mengabaikan biaya, jadi belum tentu berbiaya paling kecil. Itulah yang dibandingkan
dengan A* dan Dijkstra.

Pola yang sama dipakai A*, Dijkstra, dan Greedy:
    ambil kotak dari struktur data -> kalau tujuan, selesai -> kalau bukan, masukkan tetangganya.
Perbedaannya hanya pada struktur data dan urutan pengambilan.
"""
from collections import deque

from search_common import make_result, reconstruct_path


def bfs(grid, start, event="normal"):
    """Cari rute dari `start` ke titik kumpul mana pun dengan jumlah langkah paling sedikit."""
    if not grid.is_passable(start):
        return make_result(grid, event, [], [])

    goals = set(grid.goals)
    antrean = deque([start])
    came_from = {start: None}   # sekaligus berfungsi sebagai daftar kotak yang sudah dilihat
    explored = []

    while antrean:
        cell = antrean.popleft()           # FIFO: yang masuk duluan keluar duluan
        if cell in goals:                  # uji tujuan saat DIAMBIL (konsisten dengan A*)
            return make_result(grid, event, reconstruct_path(came_from, cell), explored)
        explored.append(cell)              # kotak tujuan tidak dihitung sebagai expanded
        for nb in grid.neighbors(cell):
            if nb not in came_from:
                came_from[nb] = cell
                antrean.append(nb)

    return make_result(grid, event, [], explored)   # antrean habis: tidak ada rute
