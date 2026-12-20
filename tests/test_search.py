"""Tes otomatis. Jalankan dari folder utama proyek:  python -m pytest -v

Tes untuk algoritma yang belum diimplementasi otomatis di-SKIP (bukan gagal).
"""
import pytest

from astar import astar
from bfs import bfs
from cost import BIAYA_AMAN, BIAYA_BAHAYA, TAMBAHAN_GEMPA, TAMBAHAN_KEBAKARAN, step_cost
from dijkstra import dijkstra
from greedy import greedy
from grid import BAHAYA, grid_from_scenario, load_scenarios
from search_common import heuristic

SKENARIO = load_scenarios()
ALGO = {"A*": astar, "BFS": bfs, "Dijkstra": dijkstra, "Greedy": greedy}


def semua_kasus():
    """Setiap skenario, plus S6 dalam kondisi setelah blokade susulan."""
    kasus = []
    for sid, sc in SKENARIO.items():
        kasus.append((sid, grid_from_scenario(sc), tuple(sc["start"]), sc["event"]))
        if "tanda_susulan" in sc:
            kasus.append((sid + "-susulan", grid_from_scenario(sc, include_susulan=True),
                          tuple(sc["start"]), sc["event"]))
    return kasus


KASUS = semua_kasus()
IDS = [k[0] for k in KASUS]


def jalankan(fn, grid, start, event):
    try:
        return fn(grid, start, event)
    except NotImplementedError:
        pytest.skip(f"{fn.__name__} belum diimplementasi")


def test_biaya_langkah():
    sc = SKENARIO["S2"]
    g = grid_from_scenario(sc)
    assert step_cost(g, (7, 12), "normal") == BIAYA_AMAN
    assert step_cost(g, (6, 5), "normal") == BIAYA_BAHAYA
    assert step_cost(g, (6, 5), "kebakaran") == BIAYA_BAHAYA + TAMBAHAN_KEBAKARAN
    assert step_cost(g, (2, 23), "gempa") == BIAYA_AMAN + TAMBAHAN_GEMPA   # (2,23) bersebelahan dengan kaca


def test_bfs_menemukan_rute_valid_di_s1():
    sc = SKENARIO["S1"]
    g, start = grid_from_scenario(sc), tuple(sc["start"])
    h = bfs(g, start, "normal")
    assert h.found
    assert h.path[0] == start and h.path[-1] in g.goals
    for a, b in zip(h.path, h.path[1:]):                      # tiap langkah harus bersebelahan
        assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
        assert g.is_passable(b)


@pytest.mark.parametrize("nama", list(ALGO))
def test_s5_tidak_ada_rute(nama):
    sc = SKENARIO["S5"]
    h = jalankan(ALGO[nama], grid_from_scenario(sc), tuple(sc["start"]), sc["event"])
    assert not h.found


@pytest.mark.parametrize("kasus", KASUS, ids=IDS)
def test_astar_sama_dengan_dijkstra(kasus):
    _, g, start, event = kasus
    a = jalankan(astar, g, start, event)
    d = jalankan(dijkstra, g, start, event)
    assert a.found == d.found
    if a.found:
        assert a.total_cost == pytest.approx(d.total_cost)    # bukti A* optimal


@pytest.mark.parametrize("kasus", KASUS, ids=IDS)
def test_bfs_dan_greedy_tidak_lebih_murah_dari_dijkstra(kasus):
    _, g, start, event = kasus
    d = jalankan(dijkstra, g, start, event)
    for fn in (bfs, greedy):
        h = jalankan(fn, g, start, event)
        assert h.found == d.found
        if d.found:
            assert h.total_cost >= d.total_cost - 1e-9


@pytest.mark.parametrize("kasus", KASUS, ids=IDS)
def test_heuristik_admissible(kasus):
    _, g, start, event = kasus
    d = jalankan(dijkstra, g, start, event)
    if d.found:
        assert heuristic(start, g.goals) <= d.total_cost
