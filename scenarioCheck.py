from astar import astar
from bfs import bfs
from dijkstra import dijkstra
from greedy import greedy
from grid import WALL, grid_from_scenario, load_scenarios


def cek_format(sid, sc):
    masalah = []
    rows = sc["map"]
    if len({len(r) for r in rows}) != 1:
        masalah.append("panjang baris peta tidak sama")
        return masalah
    g = grid_from_scenario(sc, include_susulan=True)
    if not g.goals:
        masalah.append("tidak ada titik kumpul 'E'")
    if not g.in_bounds(tuple(sc["start"])) or g.tile(tuple(sc["start"])) == WALL:
        masalah.append(f"titik awal {sc['start']} di luar peta atau di dinding")
    for cell in g.marks:
        if not g.in_bounds(cell) or g.tile(cell) == WALL:
            masalah.append(f"tanda {list(cell)} di luar peta atau di dinding")
    return masalah


def jalan(fn, sc, susulan=False, event=None):
    g = grid_from_scenario(sc, include_susulan=susulan)
    return fn(g, tuple(sc["start"]), event or sc["event"])


def cek_tujuan(sid, sc):
    """Kembalikan (lulus, keterangan) sesuai tujuan skenario di proposal."""
    a, d, b, gr = (jalan(f, sc) for f in (astar, dijkstra, bfs, greedy))
    if sid == "S1":
        ok = a.total_cost == d.total_cost == b.total_cost == gr.total_cost and a.expanded < d.expanded
        return ok, f"biaya semua {a.total_cost}; A* periksa {a.expanded} vs Dijkstra {d.expanded}"
    if sid == "S2":
        ok = (b.hazard_cells > 0 or gr.hazard_cells > 0) and a.hazard_cells == 0 and a.total_cost < b.total_cost
        return ok, f"BFS lewat {b.hazard_cells} kotak bahaya (biaya {b.total_cost}); A* {a.hazard_cells} (biaya {a.total_cost})"
    if sid == "S3":
        normal = jalan(astar, sc, event="normal")
        ok = a.path != normal.path
        return ok, f"rute A* saat gempa {'berbeda' if ok else 'SAMA'} dengan saat normal"
    if sid == "S4":
        ok = gr.total_cost > a.total_cost
        return ok, f"Greedy biaya {gr.total_cost} vs A* {a.total_cost}"
    if sid == "S5":
        ok = not any(h.found for h in (a, d, b, gr))
        return ok, "semua algoritma: tidak ada rute" if ok else "masih ada algoritma yang menemukan rute"
    if sid == "S6":
        sesudah = jalan(astar, sc, susulan=True)
        ok = sesudah.found and sesudah.path != a.path
        return ok, f"biaya sebelum {a.total_cost}, sesudah blokade {sesudah.total_cost}"
    return True, "tidak ada aturan cek khusus"


if __name__ == "__main__":
    semua_ok = True
    for sid, sc in load_scenarios().items():
        masalah = cek_format(sid, sc)
        if masalah:
            semua_ok = False
            print(f"[GAGAL] {sid}: " + "; ".join(masalah))
            continue
        ok, ket = cek_tujuan(sid, sc)
        semua_ok &= ok
        print(f"[{'OK' if ok else 'GAGAL'}] {sid} {sc['nama']}: {ket}")
    print("\nSemua preset sesuai tujuan." if semua_ok else "\nAda preset yang perlu diperbaiki.")
