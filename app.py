"""app.py: tampilan web Streamlit SafeRoute.

Jalankan:  streamlit run app.py
"""
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from astar import astar
from bfs import bfs
from cost import EVENTS
from dijkstra import dijkstra
from greedy import greedy
from grid import BAHAYA, EXIT, GLASS, TERBLOKIR, WALL, grid_from_scenario, load_scenarios
from benchmark import benchmark_one

ALGORITMA = {"A*": astar, "BFS": bfs, "Dijkstra": dijkstra, "Greedy": greedy}
# urutan warna: lantai, dinding, kaca, titik kumpul, bahaya, terblokir
WARNA = ["#f5f5f5", "#444444", "#9fd3e6", "#6aa84f", "#f4b183", "#c00000"]

st.set_page_config(page_title="SafeRoute", layout="wide", page_icon="🚨")
SCENARIOS = load_scenarios()


def gambar_grid(grid, start, hasil=None, rute_lama=None):
    """Gambar peta. Jika `hasil` ada, tampilkan kotak diperiksa (titik abu-abu) dan rute (garis biru).
        rute_lama: rute sebelum blokade susulan, digambar putus-putus.
    """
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
    if rute_lama:
        ax.plot([c for _, c in rute_lama], [r for r, _ in rute_lama], color="#555555", linewidth=2, linestyle="--", zorder=3)

    ax.plot(start[1], start[0], marker="*", color="#1f77b4", markersize=16, markeredgecolor="white", zorder=4)
    legenda = [Patch(facecolor=w, edgecolor="#999999", label=l) for w, l in
               zip(WARNA, ["Lantai (aman)", "Dinding", "Kaca", "Titik Kumpul", "Bahaya", "Terblokir"])]
    legenda += [Line2D([], [], marker="*", color="#1f77b4", linestyle="", markersize=12, label="Titik Awal"),
                Line2D([], [], marker="o", color="#888888", linestyle="", markersize=5, label="Kotak Diperiksa"),
                Line2D([], [], color="#1f77b4", linewidth=3, label="Rute")]
    if rute_lama:
        legenda.append(Line2D([], [], color="#555555", linewidth=2, linestyle="--", label="Rute sebelum blokade"))
    ax.legend(handles=legenda, loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8, frameon=False)
    return fig


# ---------- Keadaan (state) ----------
# st.session_state menyimpan data agar tidak hilang setiap kali halaman dijalankan ulang.
st.sidebar.subheader("Skenario")
pilihan = st.sidebar.selectbox("Skenario", list(SCENARIOS),
                               format_func=lambda k: f"{k}: {SCENARIOS[k]['nama']}",
                               label_visibility="collapsed")
sc = SCENARIOS[pilihan]
if st.session_state.get("skenario_aktif") != pilihan:      # skenario baru dipilih: muat ulang
    st.session_state["skenario_aktif"] = pilihan
    st.session_state["tanda"] = dict(grid_from_scenario(sc).marks)
    st.session_state["start_r"], st.session_state["start_c"] = sc["start"]
    st.session_state["event"] = sc["event"]
    st.session_state["rute_lama"] = None

grid = grid_from_scenario(sc)
grid.marks = dict(st.session_state["tanda"])

# ---------- Sidebar ----------
st.sidebar.subheader("Opsi")
event = st.sidebar.selectbox("Jenis Kejadian", EVENTS, key="event", format_func=str.capitalize)
algo = st.sidebar.selectbox("Algoritma Ditampilkan", list(ALGORITMA))
st.sidebar.subheader("Posisi Awal")
st.sidebar.number_input("Baris", 0, grid.height - 1, key="start_r")
st.sidebar.number_input("Kolom", 0, grid.width - 1, key="start_c")

st.sidebar.subheader("Tandai Kotak")
mr = st.sidebar.number_input("Baris", 0, grid.height - 1, 0, key="mark_r")
mc = st.sidebar.number_input("Kolom", 0, grid.width - 1, 0, key="mark_c")
kondisi = st.sidebar.selectbox("Kondisi", ["Aman (hapus tanda)", BAHAYA, TERBLOKIR], format_func=str.capitalize)
if st.sidebar.button("Terapkan Tanda"):
    cell = (int(mr), int(mc))
    if grid.tile(cell) == WALL:
        st.sidebar.warning("Kotak merupakan dinding, tidak bisa ditandai.")
    else:
        if kondisi == BAHAYA or kondisi == TERBLOKIR:
            st.session_state["tanda"][cell] = kondisi
        else:
            st.session_state["tanda"].pop(cell, None)
        st.rerun()
if st.sidebar.button("Reset Tanda"):
    st.session_state["tanda"] = dict(grid_from_scenario(sc).marks)
    st.session_state["rute_lama"] = None
    st.rerun()
st.sidebar.subheader("Blokade Susulan")
ada_susulan = "tanda_susulan" in sc
if st.sidebar.button("Tambah Blokade Susulan", disabled=not ada_susulan, help="Hanya untuk skenario yang punya 'tanda_susulan' (misalnya S6)."):
    start_now = (int(st.session_state["start_r"]), int(st.session_state["start_c"]))
    try:
        sebelum = ALGORITMA[algo](grid, start_now, event)
        st.session_state["rute_lama"] = sebelum.path if sebelum.found else None
    except NotImplementedError:
        st.session_state["rute_lama"] = None
    for kondisi_baru, daftar in sc["tanda_susulan"].items():
        for r, c in daftar:
            st.session_state["tanda"][(r, c)] = kondisi_baru
    st.rerun()

# ---------- Halaman utama ----------
st.title("SafeRoute: Campus Emergency Evacuation Route")
st.caption(
    f"**Skenario:** {pilihan}: {sc['nama']}  \n"
    f"**Jenis kejadian:** {event}  \n"
    f"**Algoritma:** {algo}"
)
if st.session_state.get("rute_lama"):
    st.info("Blokade susulan ditambahkan. Garis putus-putus = rute sebelumnya, garis biru = rute baru.")

start = (int(st.session_state["start_r"]), int(st.session_state["start_c"]))
if not grid.is_passable(start):
    st.error("Posisi awal berada pada dinding atau kotak yang terblokir. Ubah baris/kolom awal.")
    st.stop()

hasil = None
try:
    hasil = ALGORITMA[algo](grid, start, event)
except NotImplementedError:
    st.info(f"{algo} belum diimplementasi. Peta tetap ditampilkan tanpa rute.")

kiri, kanan = st.columns([3, 2])
with kiri:
    fig = gambar_grid(grid, start, hasil, st.session_state.get("rute_lama"))
    st.pyplot(fig)
    plt.close(fig)
with kanan:
    if hasil is not None:
        if hasil.found:
            m1, m2 = st.columns(2)
            m1.metric("Total Biaya", hasil.total_cost)
            m2.metric("Panjang Jalur (kotak)", hasil.path_length)
            m3, m4 = st.columns(2)
            m3.metric("Kotak Bahaya yang Dilalui", hasil.hazard_cells)
            m4.metric("Kotak Diperiksa", hasil.expanded)
        else:
            st.warning("Tidak ada rute menuju titik kumpul manapun.")

st.subheader("Perbandingan 4 Algoritma")
tabel = []
for nama, fn in ALGORITMA.items():
    try:
        h = benchmark_one(fn, grid, start, event)
    except NotImplementedError:
        tabel.append({"Algoritma": nama, "Rute?": "belum diimplementasi"})
        continue
    tabel.append({"Algoritma": nama, "Rute?": "Ya" if h.found else "Tidak",
                  "Total Biaya": h.total_cost if h.found else None,
                  "Panjang Jalur": h.path_length if h.found else None,
                  "Kotak Bahaya": h.hazard_cells if h.found else None,
                  "Kotak Diperiksa": h.expanded,
                  "Waktu (ms)": round(h.runtime_ms, 3)})
st.dataframe(tabel, hide_index=True)
st.caption("Waktu merupakan rata-rata 50x jalan tanpa menggambar peta sehingga angka bisa sedikit berbeda setiap dimuat.")
