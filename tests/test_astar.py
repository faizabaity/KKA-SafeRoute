"""Tes tambahan A* (Anggota 1): A* vs Dijkstra dan kasus tepi.

Jalankan dari folder utama proyek:  python -m pytest -v
"""
import pytest

from astar import astar
from bfs import bfs
from dijkstra import dijkstra
from greedy import greedy
from grid import TERBLOKIR, WALL, grid_from_scenario, load_scenarios

SKENARIO = load_scenarios()
ALGO = {"A*": astar, "BFS": bfs, "Dijkstra": dijkstra, "Greedy": greedy}


def semua_kasus():
    kasus = []
    for sid, sc in SKENARIO.items():
        kasus.append((sid, grid_from_scenario(sc), tuple(sc["start"]), sc["event"]))
        if "tanda_susulan" in sc:
            kasus.append((sid + "-susulan", grid_from_scenario(sc, include_susulan=True),
                          tuple(sc["start"]), sc["event"]))
    return kasus


KASUS = semua_kasus()
IDS = [k[0] for k in KASUS]


# ---------- A* vs Dijkstra ----------

@pytest.mark.parametrize("kasus", KASUS, ids=IDS)
def test_astar_tidak_memeriksa_lebih_banyak_dari_dijkstra(kasus):
    """Biaya sama (sudah dicek di test_search.py), tetapi A* lebih hemat atau sama."""
    _, g, start, event = kasus
    a, d = astar(g, start, event), dijkstra(g, start, event)
    assert a.expanded <= d.expanded


@pytest.mark.parametrize("kasus", KASUS, ids=IDS)
def test_rute_semua_algoritma_valid(kasus):
    """Setiap rute dimulai di start, berakhir di titik kumpul, dan tiap langkah sah."""
    _, g, start, event = kasus
    for nama, fn in ALGO.items():
        h = fn(g, start, event)
        if not h.found:
            continue
        assert h.path[0] == start, nama
        assert h.path[-1] in g.goals, nama
        for a, b in zip(h.path, h.path[1:]):
            assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1, nama
            assert g.is_passable(b), nama


# ---------- Kasus tepi ----------

def _grid(sid="S1"):
    sc = SKENARIO[sid]
    return grid_from_scenario(sc), tuple(sc["start"]), sc["event"]


@pytest.mark.parametrize("nama", list(ALGO))
def test_start_di_titik_kumpul(nama):
    g, _, event = _grid()
    goal = g.goals[0]
    h = ALGO[nama](g, goal, event)
    assert h.found and h.path == [goal]
    assert h.total_cost == 0 and h.expanded == 0


@pytest.mark.parametrize("nama", list(ALGO))
def test_start_di_dinding(nama):
    g, _, event = _grid()
    assert g.tile((0, 0)) == WALL
    h = ALGO[nama](g, (0, 0), event)
    assert not h.found and h.expanded == 0


@pytest.mark.parametrize("nama", list(ALGO))
def test_start_terblokir(nama):
    g, start, event = _grid()
    g.mark(start, TERBLOKIR)
    h = ALGO[nama](g, start, event)
    assert not h.found and h.expanded == 0


@pytest.mark.parametrize("kasus", KASUS, ids=IDS)
def test_astar_memilih_titik_kumpul_termurah(kasus):
    """Satu kali A* ke titik kumpul terdekat = biaya terkecil dari A* ke tiap titik kumpul satu per satu."""
    _, g, start, event = kasus
    gabungan = astar(g, start, event)
    biaya_per_tujuan = []
    for goal in list(g.goals):
        g1 = grid_from_scenario({"map": g.rows})
        g1.marks = dict(g.marks)
        g1.goals = [goal]
        h = astar(g1, start, event)
        if h.found:
            biaya_per_tujuan.append(h.total_cost)
    if biaya_per_tujuan:
        assert gabungan.found and gabungan.total_cost == min(biaya_per_tujuan)
    else:
        assert not gabungan.found


@pytest.mark.parametrize("kasus", KASUS, ids=IDS)
def test_astar_deterministik(kasus):
    """Dijalankan dua kali, hasilnya harus persis sama (tie-break memakai urutan masuk)."""
    _, g, start, event = kasus
    a1, a2 = astar(g, start, event), astar(g, start, event)
    assert a1.path == a2.path and a1.explored == a2.explored