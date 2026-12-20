# SafeRoute: Campus Emergency Evacuation Route

Simulasi web untuk mencari rute evakuasi terbaik di dalam gedung kampus saat terjadi gempa atau kebakaran. Denah lantai dasar dimodelkan sebagai grid, lalu algoritma **A\*** mencari rute berbiaya terkecil menuju titik kumpul. Hasilnya bisa dibandingkan langsung dengan BFS, Greedy Best-First Search, dan Dijkstra pada peta yang sama.

**Link Akses:** [SafeRoute - Web](https://kka-saferoute.streamlit.app/)

---

## Apa yang bisa dilakukan

- Memilih salah satu dari 6 skenario evakuasi (normal, kebakaran, gempa, dan kasus khusus).
- Mengubah jenis kejadian, titik awal, dan kondisi tiap kotak (aman, bahaya, terblokir).
- Melihat rute yang ditemukan, kotak yang diperiksa algoritma, dan angka-angka perbandingannya.
- Menambahkan blokade baru di tengah simulasi dan melihat bagaimana rute berubah.

## Cara memakai

Semua kontrol ada di panel kiri (sidebar).

1. **Pilih skenario** pada menu *Skenario*. Peta dan titik awal otomatis menyesuaikan.
2. **Pilih jenis kejadian** (*normal*, *kebakaran*, atau *gempa*). Jenis kejadian mengubah biaya kotak tertentu (lihat bagian "Cara biaya dihitung").
3. **Pilih algoritma** pada *Algoritma Ditampilkan* untuk menggambar rutenya di peta.
4. **Geser titik awal** dengan *Baris Awal* dan *Kolom Awal*.
5. **Tandai kotak** di bagian *Tandai Kotak*: isi baris dan kolom, pilih kondisi (*Aman*, *bahaya*, atau *terblokir*), lalu klik **Terapkan Tanda**. Klik **Reset Tanda** untuk kembali ke kondisi awal skenario.
6. **Blokade susulan:** pada skenario yang mendukungnya (misalnya S6), klik **Tambah Blokade Susulan**. Rute lama digambar putus-putus dan rute baru sebagai garis biru.

Koordinat dihitung dari **0**, dimulai dari pojok kiri atas peta. Baris adalah sumbu vertikal dan kolom adalah sumbu horizontal.

## Membaca peta

| Tampilan | Arti |
| --- | --- |
| Bintang biru | Titik awal |
| Hijau | Titik kumpul (tujuan) |
| Oranye | Kotak bahaya (boleh dilewati, tapi mahal) |
| Merah | Kotak terblokir (tidak bisa dilewati) |
| Biru muda | Kaca (berpengaruh saat gempa) |
| Abu-abu gelap | Dinding |
| Titik abu-abu | Kotak yang diperiksa algoritma |
| Garis biru | Rute yang ditemukan |
| Garis putus-putus | Rute sebelum blokade susulan |

Di sebelah peta ada empat angka: **Total Biaya**, **Panjang Jalur**, **Kotak Bahaya yang Dilalui**, dan **Kotak Diperiksa**. Di bawahnya ada tabel perbandingan keempat algoritma, lengkap dengan waktu proses rata-rata.

## Skenario

| ID | Skenario | Yang ingin ditunjukkan |
| --- | --- | --- |
| S1 | Normal, tanpa bahaya | Kondisi dasar sebagai pembanding |
| S2 | Kebakaran di koridor utama | Rute menghindari kotak bahaya |
| S3 | Gempa di dekat kaca | Biaya naik di sekitar kaca |
| S4 | Jebakan berbentuk U | Greedy bisa tertipu jalan buntu |
| S5 | Semua pintu keluar terblokir | Aplikasi memberi tahu bahwa tidak ada rute |
| S6 | Rute ulang setelah blokade baru | Rute dihitung ulang saat kondisi berubah |

## Cara biaya dihitung

Aplikasi meminimalkan **satu angka: total biaya**, yaitu gabungan jarak dan risiko. Jarak, jumlah kotak bahaya, dan waktu proses hanya ditampilkan sebagai informasi.

| Kondisi kotak | Biaya masuk |
| --- | --- |
| Aman | 1 |
| Bahaya | 5 |
| Bahaya saat kebakaran | 5 + 2 = 7 |
| Dekat kaca saat gempa | 1 + 3 = 4 |
| Terblokir | Tidak bisa dilewati |

Kotak awal tidak dihitung dalam total biaya.

## Algoritma yang dibandingkan

| Algoritma | Cara kerja singkat | Rute berbiaya terkecil? |
| --- | --- | --- |
| **A\*** | Menimbang biaya yang sudah dikeluarkan dan perkiraan sisa jarak | Ya |
| **Dijkstra** | Menimbang biaya yang sudah dikeluarkan saja | Ya |
| **BFS** | Memeriksa per lapisan jarak, tanpa memperhitungkan biaya | Tidak selalu |
| **Greedy Best-First** | Hanya melihat perkiraan jarak ke tujuan | Tidak selalu |

A\* memakai **jarak Manhattan** ke titik kumpul terdekat sebagai perkiraan sisa jarak. Karena biaya satu langkah tidak pernah kurang dari 1, perkiraan ini tidak pernah melebihi biaya sebenarnya (*admissible*), sehingga A\* dijamin menemukan rute optimal dengan pemeriksaan kotak yang lebih sedikit daripada Dijkstra.

## Menjalankan di komputer sendiri

Butuh Python 3.10 atau lebih baru.

```bash
python -m venv .venv
.venv\Scripts\activate             # Windows PowerShell
# source .venv/bin/activate        # macOS / Linux
python -m pip install -r requirements.txt

python -m streamlit run app.py
```

Aplikasi terbuka di `http://localhost:8501`. Untuk mengukur semua skenario sekaligus, jalankan `python benchmark.py`. Hasilnya disimpan di `hasil_benchmark.csv`.

## Teknologi

Python, Streamlit, Matplotlib, dan NumPy.

## Keterbatasan

- Peta berupa grid dengan gerakan 4 arah (atas, bawah, kiri, kanan), tanpa gerak diagonal.
- Hanya satu lantai (lantai dasar).
- Kondisi kotak ditandai manual oleh pengguna. Aplikasi tidak mendeteksi bahaya secara otomatis.
- Angka biaya adalah asumsi simulasi dan belum divalidasi dengan data evakuasi nyata.

## Tim

Final Project mata kuliah Konsep Kecerdasan Artifisial oleh Kelompok 4.

- Nagita Aliya Sanopa (5025251032)
- Deborah Amalia Sheraviningrum (5025251072)
- Faizaturrahmah Baity (5025251112)
- Kyla Rahma Maulida (5025251142)
