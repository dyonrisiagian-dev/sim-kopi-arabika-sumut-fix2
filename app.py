import streamlit as st
import pandas as pd
from database import get_engine, get_database_url, list_public_tables, load_public_table, run_readonly_query
from dashboard import guess_column, prepare_data, render_dashboard

st.set_page_config(page_title="SIKASU | Sistem Informasi Kopi Arabika Sumatera Utara",
                   page_icon="assets/sikasu_logo.svg", layout="wide")
st.markdown("""
<style>
[data-testid="stSidebar"] {background:#F2F5EF;border-right:1px solid #DFE7DC}
.block-container {max-width:1450px;padding-top:1.2rem}
div.stButton>button {border-radius:10px;font-weight:650}
</style>
""", unsafe_allow_html=True)

st.sidebar.image("assets/sikasu_logo.svg", use_container_width=True)
st.sidebar.caption("Sistem Informasi Kopi Arabika Sumatera Utara")
st.sidebar.markdown("---")
mode = st.sidebar.radio("Sumber data", ["Database Neon", "Upload CSV", "Data contoh"])
raw = None
source = ""
note = ""

if mode == "Database Neon":
    url = get_database_url()
    if not url:
        st.title("SIKASU")
        st.info("Koneksi Neon belum diatur. Tambahkan NEON_DATABASE_URL pada Streamlit Secrets. Untuk melihat tampilan, pilih Data contoh.")
        st.code('NEON_DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DB?sslmode=require"', language="toml")
        st.stop()
    try:
        engine = get_engine(url)
        tables = list_public_tables(engine)
        if not tables:
            st.error("Tidak ditemukan tabel atau view pada schema public.")
            st.stop()
        method = st.sidebar.radio("Cara mengambil data", ["Pilih tabel/view", "Query SQL khusus"])
        if method == "Pilih tabel/view":
            with st.sidebar.form("load_table"):
                table = st.selectbox("Tabel sumber", tables)
                go = st.form_submit_button("Muat data", type="primary", use_container_width=True)
            if go or st.session_state.get("table_loaded") == table:
                if go or "raw_neon" not in st.session_state:
                    with st.spinner("Membaca database Neon..."):
                        st.session_state.raw_neon = load_public_table(engine, table)
                        st.session_state.table_loaded = table
                raw = st.session_state.raw_neon.copy()
                source = f"Neon · public.{table}"
                note = "Data dibaca dari tabel/view Neon."
            else:
                st.title("SIKASU")
                st.info("Pilih tabel/view, lalu klik Muat data.")
                st.stop()
        else:
            with st.sidebar.expander("Struktur tabel"):
                from sqlalchemy import inspect
                inspector = inspect(engine)
                for t in tables:
                    try:
                        st.caption(f"public.{t}: " + ", ".join(c["name"] for c in inspector.get_columns(t, schema="public")))
                    except Exception:
                        pass
            st.title("SIKASU")
            sql = st.text_area("Query SELECT untuk menggabungkan tabel", height=180,
                placeholder="SELECT ... AS kabupaten, ... AS kecamatan, ... AS produksi_ton, ... AS tahun FROM ...")
            if st.button("Jalankan query", type="primary"):
                try:
                    st.session_state.sql_data = run_readonly_query(engine, sql)
                    st.session_state.sql_text = sql
                except Exception as e:
                    st.error(f"Query gagal: {e}")
            if st.session_state.get("sql_text") == sql and "sql_data" in st.session_state:
                raw = st.session_state.sql_data.copy()
                source = "Neon · Query SELECT"
                note = "Hasil query baca-saja dari Neon."
            else:
                st.stop()
    except Exception as e:
        st.error("Koneksi atau pembacaan Neon gagal. Periksa Secrets dan struktur database.")
        with st.expander("Detail teknis"):
            st.code(str(e))
        st.stop()
elif mode == "Upload CSV":
    st.title("SIKASU")
    upload = st.file_uploader("Unggah CSV data kopi arabika", type=["csv"])
    if upload is None:
        st.info("Pilih file CSV untuk memulai.")
        st.stop()
    try:
        raw = pd.read_csv(upload)
        source = f"CSV · {upload.name}"
        note = "Data berasal dari file yang diunggah."
    except Exception as e:
        st.error(f"CSV tidak dapat dibaca: {e}")
        st.stop()
else:
    raw = pd.read_csv("sample_data.csv")
    source = "DATA CONTOH / SIMULASI"
    note = "Data contoh hanya untuk menguji tampilan, bukan statistik resmi kopi Arabika Sumatera Utara."
    st.warning("MODE DEMO: data yang tampil adalah simulasi, bukan data resmi.")

if raw is None or raw.empty:
    st.warning("Tidak ada data yang dapat dianalisis.")
    st.stop()

st.sidebar.markdown("---")
st.sidebar.markdown("### Pemetaan kolom")
cols = raw.columns.tolist()
def choose(label, target, optional=False):
    guessed = guess_column(cols, target)
    opts = ["— Tidak digunakan —"] + cols
    default = opts.index(guessed) if guessed in opts else 0
    v = st.sidebar.selectbox(label, opts, index=default, key=f"col_{target}")
    return None if v == opts[0] else v

mapping = {
    "kabupaten": choose("Kabupaten/kota", "kabupaten"),
    "kecamatan": choose("Kecamatan", "kecamatan"),
    "produksi": choose("Produksi", "produksi"),
    "tahun": choose("Tahun (opsional)", "tahun", True),
}
unit = st.sidebar.selectbox("Satuan produksi", ["Ton", "Kilogram (kg)", "Kuintal"])
try:
    data, quality = prepare_data(raw, mapping, unit)
except Exception as e:
    st.error(f"Data belum dapat dianalisis: {e}")
    st.info("Pilih kolom kabupaten, kecamatan, dan produksi pada sidebar.")
    st.write("Kolom yang tersedia:", cols)
    st.stop()

if quality["baris_dibuang"]:
    st.sidebar.warning(f"{quality['baris_dibuang']} baris tidak valid diabaikan.")
render_dashboard(data, source, note)
