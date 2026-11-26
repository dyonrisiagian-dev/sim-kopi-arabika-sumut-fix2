# SIKASU — Sistem Informasi Kopi Arabika Sumatera Utara

Dashboard Streamlit untuk analisis data kopi Arabika berdasarkan kabupaten dan kecamatan. Mendukung database Neon PostgreSQL, unggah CSV, dan data demo.

## Isi repository
- `app.py`: aplikasi utama dan pemilihan sumber data.
- `dashboard.py`: grafik, tabel peringkat, filter, dan analisis deskriptif.
- `database.py`: koneksi dan pembacaan Neon PostgreSQL.
- `assets/sikasu_logo.svg`: logo SIKASU bertema kopi Arabika.
- `requirements.txt`: dependensi Python.
- `sample_data.csv`: data contoh simulasi untuk mencoba tampilan.

## Upload GitHub dan deploy
1. Ekstrak ZIP proyek ini.
2. Buat repository baru di GitHub.
3. Upload seluruh isi folder ke root repository, termasuk folder `assets` dan `.streamlit`.
4. Buka Streamlit Community Cloud, pilih repository, branch `main`, dan entrypoint `app.py`.
5. Pada Advanced settings → Secrets, masukkan:

```toml
NEON_DATABASE_URL = "postgresql://USERNAME:PASSWORD@HOST/DBNAME?sslmode=require"
```

6. Deploy. Pada sidebar pilih Database Neon, pilih tabel/view, muat data, lalu petakan kolom kabupaten, kecamatan, produksi, dan tahun.

## Jika data berada di beberapa tabel
Pilih **Query SQL khusus**. Lihat nama tabel dan kolom pada sidebar, kemudian buat query `SELECT` yang menghasilkan kolom `kabupaten`, `kecamatan`, `produksi_ton`, dan opsional `tahun`. Query dibatasi baca-saja.

## Struktur minimal data
| Kolom | Wajib |
|---|---|
| kabupaten | Ya |
| kecamatan | Ya |
| produksi | Ya |
| tahun | Opsional |

Aplikasi menyediakan pemetaan kolom dan konversi satuan Ton, Kilogram, atau Kuintal.

**Penting:** `sample_data.csv` hanya data simulasi, bukan statistik resmi kopi Arabika Sumatera Utara. Ganti dengan data penelitian/instansi yang telah diverifikasi sebelum menyampaikan hasil.

Jangan unggah `.streamlit/secrets.toml` atau connection string dengan password ke GitHub.
