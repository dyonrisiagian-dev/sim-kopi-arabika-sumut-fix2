import re
import pandas as pd
import plotly.express as px
import streamlit as st

COLORS = ["#285943","#A64B35","#D5A64A","#789B76","#6D8295","#B96F4B","#B8C8A9","#785D46"]
ALIASES = {
 "kabupaten":["kabupaten","nama_kabupaten","kab_kota","kabupaten_kota","kabkota"],
 "kecamatan":["kecamatan","nama_kecamatan","kec"],
 "produksi":["produksi_ton","produksi","jumlah_produksi","total_produksi","hasil_produksi","production","tonase"],
 "tahun":["tahun","year","tahun_data","periode"]
}
def norm(x): return re.sub(r"[^a-z0-9]+","_",str(x).lower()).strip("_")
def guess_column(cols, target):
    by = {norm(c):c for c in cols}
    for a in ALIASES[target]:
        if a in by: return by[a]
    for n,c in by.items():
        if target in n or (target=="produksi" and "production" in n) or (target=="tahun" and "year" in n):
            return c
    return None
def number(v):
    if pd.isna(v): return None
    if isinstance(v,(int,float)): return float(v)
    s=str(v).strip().replace(" ","")
    if "," in s and "." in s:
        s=s.replace(".","").replace(",",".") if s.rfind(",")>s.rfind(".") else s.replace(",","")
    elif "," in s:
        p=s.split(","); s=s.replace(",",".") if len(p[-1])<=2 else s.replace(",","")
    try: return float(s)
    except: return None
def prepare_data(raw,mapping,unit):
    missing=[k for k in ("kabupaten","kecamatan","produksi") if not mapping.get(k)]
    if missing: raise ValueError("Kolom wajib belum dipilih: "+", ".join(missing))
    d=pd.DataFrame()
    d["kabupaten"]=raw[mapping["kabupaten"]].astype("string").str.strip()
    d["kecamatan"]=raw[mapping["kecamatan"]].astype("string").str.strip()
    d["produksi_ton"]=raw[mapping["produksi"]].map(number)
    d["tahun"]=raw[mapping["tahun"]].astype("string").str.strip() if mapping.get("tahun") else "Tidak tersedia"
    factor={"Ton":1,"Kilogram (kg)":.001,"Kuintal":.1}[unit]
    d["produksi_ton"]*=factor
    before=len(d)
    d=d.dropna(subset=["kabupaten","kecamatan","produksi_ton"])
    d=d[(d.kabupaten!="")&(d.kecamatan!="")&(d.produksi_ton>=0)]
    return d,{"baris_dibuang":before-len(d)}
def fmt(x): return f"{x:,.2f}".replace(",","X").replace(".",",").replace("X",".")
def render_dashboard(data,source,note=""):
    st.markdown("""
    <style>
    .stApp{background:#F5F7F2;color:#25382E}
    .block-container{max-width:1500px;padding-top:1.2rem}
    .sikasu-hero{background:linear-gradient(115deg,#193E2E,#38664A 60%,#A64B35);padding:25px 28px;border-radius:20px;color:white;margin-bottom:18px}
    .sikasu-hero h1{color:white;font-size:2.1rem;margin:0;font-weight:800}
    .sikasu-hero p{color:#F3EDE2;margin:4px 0 0}
    [data-testid="stMetric"]{background:white;border:1px solid #E4EAE1;border-radius:15px;padding:14px}
    div[data-testid="stPlotlyChart"]{background:white;border:1px solid #E4EAE1;border-radius:15px;padding:7px}
    </style>
    """,unsafe_allow_html=True)
    st.markdown('<div class="sikasu-hero"><h1>☕ SIKASU</h1><p>Sistem Informasi Kopi Arabika Sumatera Utara · Dashboard analisis produksi dan wilayah</p></div>',unsafe_allow_html=True)
    f=data.copy()
    years=sorted(f.tahun.dropna().astype(str).unique())
    st.sidebar.markdown("## Filter analisis")
    if len(years)>1 and "Tidak tersedia" not in years:
        y=st.sidebar.selectbox("Tahun",["Semua tahun"]+years)
        if y!="Semua tahun": f=f[f.tahun.astype(str)==y]
    districts=sorted(f.kabupaten.unique())
    selected=st.sidebar.multiselect("Kabupaten/kota",districts,default=districts)
    f=f[f.kabupaten.isin(selected)]
    subs=sorted(f.kecamatan.unique())
    selected_sub=st.sidebar.multiselect("Kecamatan",subs,default=subs)
    f=f[f.kecamatan.isin(selected_sub)]
    st.sidebar.caption("Sumber: "+source)
    if note: st.sidebar.caption(note)
    if f.empty: st.warning("Tidak ada data untuk filter ini."); return
    kab=f.groupby("kabupaten",as_index=False).produksi_ton.sum().sort_values("produksi_ton",ascending=False)
    kec=f.groupby(["kabupaten","kecamatan"],as_index=False).produksi_ton.sum().sort_values("produksi_ton",ascending=False)
    total=f.produksi_ton.sum()
    top=kab.iloc[0]; low=kab.iloc[-1]; topk=kec.iloc[0]
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Total produksi",fmt(total)+" ton")
    c2.metric("Kabupaten/kota",kab.kabupaten.nunique())
    c3.metric("Kecamatan",len(kec))
    c4.metric("Rata-rata per kecamatan",fmt(total/len(kec))+" ton")
    t1,t2,t3=st.tabs(["📊 Dashboard wilayah","🔎 Analisis & tabel","📁 Data"])
    with t1:
        a,b=st.columns([.9,1.2])
        with a:
            pie=px.pie(kab,names="kabupaten",values="produksi_ton",hole=.58,color_discrete_sequence=COLORS,title="Kontribusi produksi per kabupaten")
            pie.update_traces(textposition="inside",texttemplate="%{percent:.1%}")
            st.plotly_chart(pie,use_container_width=True)
        with b:
            bar=px.bar(kab.sort_values("produksi_ton"),x="produksi_ton",y="kabupaten",orientation="h",color="kabupaten",color_discrete_sequence=COLORS,title="Perbandingan produksi kabupaten")
            bar.update_layout(showlegend=False,xaxis_title="Produksi (ton)",yaxis_title="")
            st.plotly_chart(bar,use_container_width=True)
        top10=kec.head(10).copy()
        top10["Wilayah"]=top10.kecamatan+" · "+top10.kabupaten
        fig=px.bar(top10.sort_values("produksi_ton"),x="produksi_ton",y="Wilayah",orientation="h",color="kabupaten",color_discrete_sequence=COLORS,title="10 kecamatan dengan produksi tertinggi")
        st.plotly_chart(fig,use_container_width=True)
        if f.tahun.nunique()>1 and "Tidak tersedia" not in years:
            trend=f.groupby("tahun",as_index=False).produksi_ton.sum()
            fig=px.line(trend,x="tahun",y="produksi_ton",markers=True,title="Tren produksi berdasarkan tahun")
            st.plotly_chart(fig,use_container_width=True)
    with t2:
        share3=kab.head(3).produksi_ton.sum()/total*100 if total else 0
        gap=kab.iloc[0].produksi_ton-kab.iloc[1].produksi_ton if len(kab)>1 else 0
        st.markdown("### Interpretasi otomatis")
        findings=[
            f"Kabupaten dengan produksi tertinggi adalah **{top.kabupaten}**, sebesar **{fmt(top.produksi_ton)} ton** ({top.produksi_ton/total*100:.1f}% dari total).",
            f"Kabupaten dengan produksi terendah adalah **{low.kabupaten}**, sebesar **{fmt(low.produksi_ton)} ton**.",
            f"Kecamatan dengan produksi tertinggi adalah **{topk.kecamatan}, {topk.kabupaten}**, sebesar **{fmt(topk.produksi_ton)} ton.",
            f"Tiga kabupaten teratas menyumbang **{share3:.1f}%** dari total produksi terpilih.",
            f"Selisih kabupaten peringkat pertama dan kedua adalah **{fmt(gap)} ton**."
        ]
        for i,x in enumerate(findings,1): st.info(f"Temuan {i}. {x}")
        st.caption("Analisis bersifat deskriptif berdasarkan data dan filter, bukan kesimpulan sebab-akibat.")
        table=kab.copy()
        table.insert(0,"Peringkat",range(1,len(table)+1))
        table["Kontribusi (%)"]=table.produksi_ton/total*100 if total else 0
        table=table.rename(columns={"kabupaten":"Kabupaten/kota","produksi_ton":"Produksi (ton)"})
        st.markdown("### Peringkat kabupaten/kota")
        st.dataframe(table.round(2),use_container_width=True,hide_index=True)
        kt=kec.copy()
        kt.insert(0,"Peringkat",range(1,len(kt)+1))
        kt=kt.rename(columns={"kabupaten":"Kabupaten/kota","kecamatan":"Kecamatan","produksi_ton":"Produksi (ton)"})
        st.markdown("### Peringkat kecamatan")
        st.dataframe(kt.round(2),use_container_width=True,hide_index=True)
    with t3:
        view=f.rename(columns={"tahun":"Tahun","kabupaten":"Kabupaten/kota","kecamatan":"Kecamatan","produksi_ton":"Produksi (ton)"})
        st.dataframe(view,use_container_width=True,hide_index=True)
        st.download_button("Unduh data terfilter (CSV)",view.to_csv(index=False).encode("utf-8-sig"),"sikasu_data.csv","text/csv")
    st.caption(f"Sumber data: {source} · Satuan produksi: ton.")
