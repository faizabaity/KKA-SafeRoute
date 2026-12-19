"""app.py: tampilan web Streamlit SafeRoute (PIC: Anggota 3).

Jalankan:  streamlit run app.py

Aturan emas: file ini HANYA mengurus tampilan. Logika pencarian ada di astar.py, bfs.py, dst.
"""
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from matplotlib.colors import ListedColormap

from astar import astar
from bfs import bfs
from cost import EVENTS
from dijkstra import dijkstra
from greedy import greedy
from grid import BAHAYA, EXIT, GLASS, TERBLOKIR, WALL, grid_from_scenario, load_scenarios

ALGORITMA = {"A*": astar, "BFS": bfs, "Dijkstra": dijkstra, "Greedy": greedy}
# urutan warna: lantai, dinding, kaca, titik kumpul, bahaya, terblokir
WARNA = ["#f5f5f5", "#444444", "#9fd3e6", "#6aa84f", "#f4b183", "#c00000"]

st.set_page_config(page_title="SafeRoute", layout="wide")
SCENARIOS = load_scenarios()


def gambar_grid(grid, start, hasil=None):
    """Gambar peta. Jika `hasil` ada, tampilkan kotak diperiksa (titik abu-abu) dan rute (garis biru)."""
    kode = np.zeros((grid.height, grid.width), dtype=int)
    for r in range(grid.height):
        for c in range(grid.width):
            kode[r, c] = {WALL: 1, GLASS: 2, EXIT: 3}.get(grid.tile((r, c)), 0)
    for cell, kondisi in grid.marks.items():
        kode[cell] = 4 if kondisi == BAHAYA else 5

    fig, ax = plt.subplots(figsize=(grid.width * 0.55 + 1, grid.height * 0.55 + 1))
    ax.imshow(kode, cmap=ListedColormap(WARNA), vmin=0, vmax=5)
    ax.set_xticks(range(grid.width))
    ax.set_yticks(range(grid.height))
    ax.set_xticks(np.arange(-0.5, grid.width), minor=True)
    ax.set_yticks(np.arange(-0.5, grid.height), minor=True)
    ax.grid(which="minor", color="#cccccc", linewidth=0.5)
    ax.tick_params(which="minor", length=0)
    ax.set_xlabel("kolom")
    ax.set_ylabel("baris")

    if hasil is not None:
        if hasil.explored:
            ax.scatter([c for _, c in hasil.explored], [r for r, _ in hasil.explored],
                       s=18, color="#888888", zorder=2)
        if hasil.found:
            ax.plot([c for _, c in hasil.path], [r for r, _ in hasil.path],
                    color="#1f77b4", linewidth=3, zorder=3)
    ax.plot(start[1], start[0], marker="*", color="#1f77b4", markersize=16,
            markeredgecolor="white", zorder=4)
    return fig


# ---------- Keadaan (state) ----------
# st.session_state menyimpan data agar tidak hilang setiap kali halaman dijalankan ulang.
pilihan = st.sidebar.selectbox("Skenario", list(SCENARIOS),
                               format_func=lambda k: f"{k}: {SCENARIOS[k]['nama']}")
sc = SCENARIOS[pilihan]
if st.session_state.get("skenario_aktif") != pilihan:      # skenario baru dipilih: muat ulang
    st.session_state["skenario_aktif"] = pilihan
    st.session_state["tanda"] = dict(grid_from_scenario(sc).marks)
    st.session_state["start_r"], st.session_state["start_c"] = sc["start"]
    st.session_state["event"] = sc["event"]

grid = grid_from_scenario(sc)
grid.marks = dict(st.session_state["tanda"])

# ---------- Sidebar ----------
event = st.sidebar.selectbox("Jenis kejadian", EVENTS, key="event")
algo = st.sidebar.selectbox("Algoritma ditampilkan", list(ALGORITMA))
st.sidebar.number_input("Baris awal", 0, grid.height - 1, key="start_r")
st.sidebar.number_input("Kolom awal", 0, grid.width - 1, key="start_c")

st.sidebar.subheader("Tandai kotak")
mr = st.sidebar.number_input("Baris", 0, grid.height - 1, 0, key="mark_r")
mc = st.sidebar.number_input("Kolom", 0, grid.width - 1, 0, key="mark_c")
kondisi = st.sidebar.selectbox("Kondisi", ["aman (hapus tanda)", BAHAYA, TERBLOKIR])
if st.sidebar.button("Terapkan tanda"):
    cell = (int(mr), int(mc))
    if grid.tile(cell) == WALL:
        st.sidebar.warning("Kotak itu dinding, tidak bisa ditandai.")
    else:
        if kondisi == BAHAYA or kondisi == TERBLOKIR:
            st.session_state["tanda"][cell] = kondisi
        else:
            st.session_state["tanda"].pop(cell, None)
        st.rerun()
if st.sidebar.button("Reset tanda"):
    st.session_state["tanda"] = dict(grid_from_scenario(sc).marks)
    st.rerun()
# TODO (Anggota 3, Hari 6): tombol "Tambah blokade susulan" untuk rute ulang (lihat 'tanda_susulan' di S6).

# ---------- Halaman utama ----------
st.title("SafeRoute: simulasi rute evakuasi")
st.caption("Bintang biru = titik awal. Hijau = titik kumpul. Oranye = bahaya. Merah = terblokir. "
           "Biru muda = kaca. Titik abu-abu = kotak yang diperiksa algoritma. Garis biru = rute.")
# TODO (Anggota 3): ganti caption di atas dengan legenda warna yang lebih rapi.

start = (int(st.session_state["start_r"]), int(st.session_state["start_c"]))
if not grid.is_passable(start):
    st.error("Titik awal berada di dinding atau kotak terblokir. Ubah baris/kolom awal.")
    st.stop()

hasil = None
try:
    hasil = ALGORITMA[algo](grid, start, event)
except NotImplementedError:
    st.info(f"{algo} belum diimplementasi. Peta tetap ditampilkan tanpa rute.")

kiri, kanan = st.columns([3, 2])
with kiri:
    fig = gambar_grid(grid, start, hasil)
    st.pyplot(fig)
    plt.close(fig)
with kanan:
    if hasil is not None:
        if hasil.found:
            m1, m2 = st.columns(2)
            m1.metric("Total biaya", hasil.total_cost)
            m2.metric("Panjang jalur (kotak)", hasil.path_length)
            m3, m4 = st.columns(2)
            m3.metric("Kotak bahaya dilalui", hasil.hazard_cells)
            m4.metric("Kotak diperiksa", hasil.expanded)
        else:
            st.warning("Tidak ada rute ke titik kumpul manapun.")

st.subheader("Perbandingan empat algoritma")
tabel = []
for nama, fn in ALGORITMA.items():
    try:
        h = fn(grid, start, event)
    except NotImplementedError:
        tabel.append({"Algoritma": nama, "Rute?": "belum diimplementasi"})
        continue
    tabel.append({"Algoritma": nama, "Rute?": "Ya" if h.found else "Tidak",
                  "Total biaya": h.total_cost if h.found else None,
                  "Panjang jalur": h.path_length if h.found else None,
                  "Kotak bahaya": h.hazard_cells if h.found else None,
                  "Kotak diperiksa": h.expanded})
st.dataframe(tabel, hide_index=True)
# TODO (Anggota 3 + 4, Hari 5): tampilkan juga waktu proses rata-rata dari benchmark.benchmark_one.
