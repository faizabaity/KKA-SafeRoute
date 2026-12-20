"""benchmark.py: pengukuran untuk sheet 'Hasil Uji' (PIC: Anggota 4).

Jalankan:  python benchmark.py
Hasilnya dicetak ke layar dan disimpan ke hasil_benchmark.csv (kolomnya mengikuti sheet Hasil Uji).
Waktu = rata-rata 50 kali jalan, tanpa menggambar peta.
"""
import csv
from time import perf_counter

from astar import astar
from bfs import bfs
from dijkstra import dijkstra
from greedy import greedy
from grid import grid_from_scenario, load_scenarios

ALGORITMA = {"A*": astar, "BFS": bfs, "Dijkstra": dijkstra, "Greedy": greedy}
RUNS = 50


def benchmark_one(fn, grid, start, event, runs=RUNS):
    """Jalankan `fn` sebanyak `runs` kali, kembalikan SearchResult dengan runtime_ms = rata-rata."""
    hasil = fn(grid, start, event)
    t0 = perf_counter()
    for _ in range(runs):
        fn(grid, start, event)
    hasil.runtime_ms = (perf_counter() - t0) / runs * 1000
    return hasil


def run_all(csv_path="hasil_benchmark.csv"):
    """Jalankan keempat algoritma di semua skenario, simpan ke CSV, lalu cetak hasil dan ringkasan."""
    baris = []
    for sid, sc in load_scenarios().items():
        grid = grid_from_scenario(sc, include_susulan=True)
        start = tuple(sc["start"])
        for nama, fn in ALGORITMA.items():
            try:
                h = benchmark_one(fn, grid, start, sc["event"])
            except NotImplementedError:
                print(f"{sid} {nama}: belum diimplementasi")
                continue
            baris.append([sid, sc["nama"], sc["event"], nama, "Ya" if h.found else "Tidak",
                        h.total_cost if h.found else "", h.path_length if h.found else "",
                        h.hazard_cells if h.found else "", h.expanded, round(h.runtime_ms, 3)])
    kepala = ["ID", "Skenario", "Jenis kejadian", "Algoritma", "Rute ditemukan?", "Total biaya",
            "Panjang jalur (kotak)", "Kotak bahaya dilalui", "Kotak diperiksa", "Rata-rata waktu (ms)"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(kepala)
        w.writerows(baris)
    for b in baris:
        print(" | ".join(str(x) for x in b))
    cetak_ringkasan(baris)

def cetak_ringkasan(baris):
    """Cetak rata-rata biaya, kotak diperiksa, dan waktu per algoritma (hanya skenario yang punya rute)."""
    print("\nRingkasan per algoritma (skenario dengan rute):")
    print("Algoritma | Rata-rata biaya | Rata-rata kotak diperiksa | Rata-rata waktu (ms)")
    for nama in ALGORITMA:
        data = [b for b in baris if b[3] == nama and b[4] == "Ya"]
        if not data:
            continue
        n = len(data)
        biaya = sum(b[5] for b in data) / n
        diperiksa = sum(b[8] for b in data) / n
        waktu = sum(b[9] for b in data) / n
        print(f"{nama} | {biaya:.2f} | {diperiksa:.1f} | {waktu:.3f}")

if __name__ == "__main__":
    run_all()
