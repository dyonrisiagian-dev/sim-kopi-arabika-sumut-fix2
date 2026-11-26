# Menghubungkan SIKASU ke Neon

1. Buka Neon Console dan salin connection string PostgreSQL.
2. Buka pengaturan aplikasi di Streamlit Community Cloud.
3. Pilih Secrets dan masukkan:

```toml
NEON_DATABASE_URL = "postgresql://USERNAME:PASSWORD@HOST/DBNAME?sslmode=require"
```

4. Simpan lalu buka aplikasi.
5. Pilih sumber Database Neon. Pilih tabel/view atau Query SQL khusus.
6. Petakan kolom kabupaten, kecamatan, produksi, dan tahun (jika tersedia).

Jangan masukkan password di source code atau repository GitHub.
