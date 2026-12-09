"""
Dashboard Gempa Bumi Global (Final Project UAS)
Sumber data: USGS Earthquake Hazards Program (GeoJSON Feed, REST API publik)
Teknologi: Python, Pandas, Streamlit, Plotly, HTML/CSS

Versi gabungan:
- Isi & fitur interaktif : dari app_gempa_v3.py (menu, peta 3 mode, analisis, mitigasi)
- Tema & warna           : dari app.py (palet biru-hijau, tampilan terang)
- Data Kejadian Gempa    : pagination 15 baris per halaman
"""

from html import escape

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

# ================================================================
# 1. KONFIGURASI HALAMAN DAN PALET WARNA
# ================================================================
st.set_page_config(
    page_title="Earthquake Monitoring | Dashboard Gempa Bumi Global",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

AKSEN = "#55BFA5"
BIRU = "#5BA8D1"
TEKS = "#28566F"

# Palet kategori memakai warna biru-hijau (sesuai tema app.py).
WARNA_KATEGORI = {
    "Minor (<4)": "#A8C9DC",
    "Light (4-4.9)": "#79CDB0",
    "Moderate (5-5.9)": "#438FB7",
    "Strong (>=6)": "#285F86",
}

# Gambar bumi dari Unsplash. Jika gambar eksternal gagal dimuat,
# gradient biru tetap menjadi latar belakang header.
EARTH_IMAGE_URL = (
    "https://images.unsplash.com/photo-1614730321146-b6fa6a46bcb4"
    "?auto=format&fit=crop&w=2000&q=85"
)

st.markdown(
    f"""
    <style>

    /* WARNA PILIHAN KATEGORI GEMPA */
    [data-testid="stMultiSelect"] [data-baseweb="tag"] {{
        background-color: #285F91 !important;
        color: white !important;
        border: 1px solid #285F91 !important;
    }}

    /* WARNA TULISAN KATEGORI */
    [data-testid="stMultiSelect"] [data-baseweb="tag"] span {{
        color: white !important;
    }}

    /* WARNA IKON HAPUS */
    [data-testid="stMultiSelect"] [data-baseweb="tag"] svg {{
        fill: white !important;
    }}

    /* EFEK HOVER */
    [data-testid="stMultiSelect"] [data-baseweb="tag"]:hover {{
        background-color: #397FAF !important;
    }}

    /* WARNA SLIDER */
    [data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {{
        background-color: #285F91 !important;
        border-color: #285F91 !important;
    }}

    /* WARNA TRACK SLIDER */
    [data-testid="stSlider"] [data-baseweb="slider"] > div > div {{
        background-color: #285F91 !important;
    }}

    :root {{
        --mint: #DDF4EC;
        --mint-strong: #55BFA5;
        --sky: #DCEFFC;
        --sky-strong: #5BA8D1;
        --ink: #28566F;
        --muted: #668397;
    }}

    .stApp {{
        background: linear-gradient(135deg, #F3FAFD 0%, #EFF9F5 100%);
        color: var(--ink);
    }}

    [data-testid="stHeader"] {{
        background: rgba(243, 250, 253, 0.75);
    }}

    .block-container {{
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }}

    /* HERO HEADER */
    .hero-header {{
        position: relative;
        overflow: hidden;
        min-height: 300px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 42px 48px;
        margin: 4px 0 26px 0;
        border-radius: 24px;
        color: #FFFFFF;
        background-image:
            linear-gradient(
                100deg,
                rgba(22, 91, 126, 0.88) 0%,
                rgba(54, 139, 169, 0.69) 52%,
                rgba(111, 190, 190, 0.28) 100%
            ),
            url("{EARTH_IMAGE_URL}");
        background-size: cover;
        background-position: center 48%;
        box-shadow: 0 14px 34px rgba(55, 119, 150, 0.18);
    }}

    .hero-eyebrow {{
        display: inline-flex;
        align-items: center;
        gap: 8px;
        width: fit-content;
        padding: 7px 13px;
        margin-bottom: 13px;
        border: 1px solid rgba(255,255,255,0.42);
        border-radius: 30px;
        background: rgba(225, 247, 246, 0.18);
        color: #E9FFFA;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 1.5px;
    }}

    .live-dot {{
        width: 8px;
        height: 8px;
        display: inline-block;
        border-radius: 50%;
        background: #A9F0D6;
        box-shadow: 0 0 0 5px rgba(169,240,214,.18);
    }}

    .hero-title {{
        color: #FFFFFF !important;
        font-size: clamp(2rem, 5vw, 3.35rem);
        line-height: 1.08;
        font-weight: 800;
        letter-spacing: 0.4px;
        margin: 0 0 10px 0;
        text-shadow: 0 2px 12px rgba(12, 54, 76, 0.2);
    }}

    .hero-title span {{ color: #C6F4E4; }}

    .hero-subtitle {{
        color: #E5F8FF;
        font-size: clamp(1rem, 2vw, 1.3rem);
        font-weight: 600;
        margin: 0 0 10px 0;
    }}

    .hero-description {{
        color: #F3FCFF;
        font-size: 0.98rem;
        max-width: 720px;
        line-height: 1.65;
        margin: 0 0 20px 0;
    }}

    .hero-meta {{
        display: flex;
        flex-wrap: wrap;
        gap: 9px;
        align-items: center;
    }}

    .hero-pill {{
        display: inline-block;
        padding: 6px 11px;
        border-radius: 20px;
        color: #F3FFFC;
        background: rgba(220, 247, 240, 0.19);
        border: 1px solid rgba(231, 255, 250, 0.35);
        font-size: 0.78rem;
        font-weight: 600;
    }}

    /* JUDUL BAGIAN */
    .section-kicker {{
        color: #55BFA5;
        font-size: .70rem;
        font-weight: 800;
        letter-spacing: 1.7px;
        text-transform: uppercase;
        margin-bottom: 3px;
    }}

    .section-heading {{
        color: #285F78;
        font-size: 1.42rem;
        font-weight: 800;
        letter-spacing: -.3px;
        margin: 0 0 13px 0;
    }}

    .section-note {{
        color: #668397;
        font-size: .86rem;
        margin: -5px 0 15px 0;
    }}

    /* KPI CARDS */
    .kpi-card {{
        background: rgba(255,255,255,0.96);
        border: 1px solid #DCEEEB;
        border-top: 4px solid var(--mint-strong);
        border-radius: 18px;
        padding: 19px 20px;
        min-height: 132px;
        box-shadow: 0 5px 16px rgba(58, 115, 140, 0.07);
        transition: transform 0.22s ease, box-shadow 0.22s ease;
    }}

    .kpi-card:hover {{
        transform: translateY(-5px);
        box-shadow: 0 11px 24px rgba(58, 115, 140, 0.14);
    }}

    .kpi-label {{
        color: #668397;
        font-size: 0.84rem;
        font-weight: 650;
        margin-bottom: 7px;
    }}

    .kpi-value {{
        color: #347FA5;
        font-size: clamp(1.35rem, 2.4vw, 2rem);
        font-weight: 800;
        line-height: 1.2;
        overflow-wrap: anywhere;
    }}

    .kpi-sub {{
        color: #91A8B5;
        font-size: 0.77rem;
        margin-top: 7px;
        line-height: 1.35;
    }}

    /* KOTAK INSIGHT */
    .insight-box {{
        background: linear-gradient(120deg, #FFFFFF 0%, #E6F7F1 100%);
        border: 1px solid #CFEAE1;
        border-left: 5px solid #69BFA7;
        border-radius: 17px;
        padding: 20px 23px;
        color: #315D70;
        line-height: 1.8;
        box-shadow: 0 5px 16px rgba(58, 115, 140, 0.06);
    }}

    /* 5 GEMPA TERKUAT */
    .top-row {{
        margin-bottom: 12px;
    }}

    .top-label {{
        color: #315D70;
        font-size: .9rem;
        margin-bottom: 5px;
    }}

    .top-track {{
        height: 10px;
        border-radius: 10px;
        background: #DCEEEB;
        overflow: hidden;
    }}

    .top-fill {{
        height: 100%;
        border-radius: 10px;
        background: linear-gradient(90deg, #79CDB0, #285F86);
    }}

    h1, h2, h3 {{
        color: #285F78;
    }}

    div[data-testid="stMetric"] {{
        background: #FFFFFF;
        border: 1px solid #DCEEEB;
        padding: 12px 15px;
        border-radius: 14px;
    }}

    div.stButton > button, div.stDownloadButton > button {{
        border-radius: 11px;
        border: 1px solid #B9DFD5;
        background: #E3F6F0;
        color: #286D78;
        font-weight: 650;
    }}

    div.stButton > button:hover, div.stDownloadButton > button:hover {{
        border-color: #70BDA8;
        background: #D2EFE6;
        color: #205C70;
    }}

    div.stButton > button:disabled {{
        background: #F0F5F6;
        border-color: #DCE7EA;
        color: #A9BBC3;
    }}

    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #E8F6F2 0%, #E8F3FB 100%);
    }}

    [data-testid="stExpander"] {{
        border: 1px solid #D8EAEF;
        border-radius: 13px;
        background: rgba(255,255,255,0.72);
    }}

    [data-testid="stTabs"] button {{
        font-weight: 700;
    }}

    @media (max-width: 700px) {{
        .hero-header {{
            min-height: 280px;
            padding: 27px 23px;
            background-position: 62% center;
        }}
        .hero-description {{
            font-size: 0.9rem;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ================================================================
# 2. EKSTRAKSI DAN PEMBERSIHAN DATA USGS
# ================================================================
BASE_URL = (
    "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/{}.geojson"
)

PILIHAN_FEED = {
    "M2.5+ | 30 hari terakhir": "2.5_month",
    "M2.5+ | 7 hari terakhir": "2.5_week",
    "M4.5+ | 30 hari terakhir": "4.5_month",
}


@st.cache_data(ttl=3600, show_spinner=False)
def muat_data(kode_feed: str) -> pd.DataFrame:
    """Mengambil GeoJSON dari USGS dan membersihkannya dengan Pandas."""
    response = requests.get(BASE_URL.format(kode_feed), timeout=30)
    response.raise_for_status()
    fitur = response.json().get("features", [])

    baris = []
    for item in fitur:
        properties = item.get("properties") or {}
        geometry = item.get("geometry") or {}
        koordinat = geometry.get("coordinates") or []

        if len(koordinat) < 2:
            continue

        baris.append(
            {
                "id": item.get("id"),
                "time": properties.get("time"),
                "mag": properties.get("mag"),
                "place": properties.get("place"),
                "lon": koordinat[0],
                "lat": koordinat[1],
                "depth": koordinat[2] if len(koordinat) > 2 else None,
                "tsunami": properties.get("tsunami"),
                "url": properties.get("url"),
            }
        )

    kolom = [
        "id", "time", "mag", "place", "lon", "lat",
        "depth", "tsunami", "url"
    ]
    df = pd.DataFrame(baris, columns=kolom)

    if df.empty:
        return df

    # Pembersihan data
    df = df.drop_duplicates(subset="id")
    df = df.dropna(subset=["mag", "lat", "lon", "time"]).copy()
    df["place"] = df["place"].fillna("Lokasi tidak diketahui")
    df["depth"] = pd.to_numeric(df["depth"], errors="coerce")
    if df["depth"].notna().any():
        df["depth"] = df["depth"].fillna(df["depth"].median())
    else:
        df["depth"] = 0

    df["mag"] = pd.to_numeric(df["mag"], errors="coerce")
    df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
    df["lon"] = pd.to_numeric(df["lon"], errors="coerce")
    df = df.dropna(subset=["mag", "lat", "lon"]).copy()

    df["waktu"] = pd.to_datetime(
        df["time"], unit="ms", utc=True, errors="coerce"
    ).dt.tz_localize(None)
    df = df.dropna(subset=["waktu"]).copy()
    df["tanggal"] = df["waktu"].dt.date
    df["wilayah"] = df["place"].str.split(", ").str[-1].str.strip()

    df["kategori"] = pd.cut(
        df["mag"],
        bins=[-float("inf"), 4, 5, 6, float("inf")],
        labels=list(WARNA_KATEGORI.keys()),
        right=False,
    ).astype(str)

    df["ukuran"] = df["mag"].clip(lower=0.5)
    return df.sort_values("waktu").reset_index(drop=True)


def kartu_kpi(label: str, nilai: str, sub: str = "") -> str:
    """Membuat kartu KPI menggunakan HTML dan CSS."""
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{nilai}</div>'
        f'<div class="kpi-sub">{sub}</div>'
        f'</div>'
    )


def rapikan(fig):
    """Menyamakan gaya tampilan grafik Plotly."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=14, r=14, t=58, b=18),
        font=dict(color=TEKS, family="Arial"),
        title_font=dict(size=17, color=TEKS),
        legend_title_font=dict(color=TEKS),
        hoverlabel=dict(bgcolor="#FFFFFF", font_color=TEKS, bordercolor="#CFE5E8"),
        title=dict(x=0.03, xanchor="left"),
    )
    return fig


# ================================================================
# MENU NAVIGASI
# ================================================================
st.sidebar.markdown("## 🧭 Menu")
menu = st.sidebar.radio(
    "Pilih halaman",
    ["🏠 Beranda", "🗺️ Peta", "📊 Analisis", "📋 Data", "🛟 Mitigasi"],
    label_visibility="collapsed",
)
st.sidebar.markdown("---")

# ================================================================
# 3. SIDEBAR DAN FILTER INTERAKTIF
# ================================================================
st.sidebar.markdown("## 🌿 Pengaturan Dashboard")
st.sidebar.caption("Atur data gempa yang ingin dianalisis.")

pilihan = st.sidebar.selectbox(
    "Periode dan magnitudo minimum",
    list(PILIHAN_FEED.keys()),
)

if st.sidebar.button("🔄 Muat ulang data USGS", width="stretch"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption("Sumber data: USGS Earthquake Hazards Program")
st.sidebar.caption("Data feed diperbarui oleh USGS; aplikasi menyimpan cache selama 1 jam.")

try:
    with st.spinner("🌍 Mengambil data gempa terbaru dari USGS..."):
        df = muat_data(PILIHAN_FEED[pilihan])
except requests.RequestException as error:
    st.error(
        "Tidak dapat mengambil data dari USGS. Periksa koneksi internet "
        "atau coba muat ulang beberapa saat lagi."
    )
    st.caption(f"Detail teknis: {error}")
    st.stop()
except (ValueError, KeyError, TypeError) as error:
    st.error("Format data dari USGS tidak dapat dibaca saat ini.")
    st.caption(f"Detail teknis: {error}")
    st.stop()

if df.empty:
    st.warning("USGS tidak mengembalikan data untuk feed yang dipilih.")
    st.stop()

mag_min = float(df["mag"].min())
mag_max = float(df["mag"].max())

if mag_min == mag_max:
    rentang_mag = (mag_min, mag_max)
    st.sidebar.info(f"Magnitudo yang tersedia: {mag_min:.1f}")
else:
    nilai_awal = min(max(mag_min, 2.5), mag_max)
    rentang_mag = st.sidebar.slider(
        "Rentang magnitudo",
        min_value=mag_min,
        max_value=mag_max,
        value=(nilai_awal, mag_max),
        step=0.1,
    )

kategori_pilih = st.sidebar.multiselect(
    "Kategori kekuatan gempa",
    options=list(WARNA_KATEGORI.keys()),
    default=list(WARNA_KATEGORI.keys()),
)

dff = df[
    df["mag"].between(rentang_mag[0], rentang_mag[1])
    & df["kategori"].isin(kategori_pilih)
].copy()


wilayah_top = dff["wilayah"].value_counts()


# ================================================================
# HALAMAN: BERANDA
# ================================================================
def beranda():
    st.markdown(
        """
        <section class="hero-header">
            <div class="hero-eyebrow"><span class="live-dot"></span> GLOBAL SEISMIC MONITORING</div>
            <h1 class="hero-title">EARTHQUAKE<br><span>MONITORING</span></h1>
            <div class="hero-subtitle">Membaca aktivitas bumi, memahami risikonya.</div>
            <p class="hero-description">
                Jelajahi aktivitas gempa bumi dunia melalui data USGS.
                Pantau lokasi episenter, bandingkan magnitudo, dan temukan
                pola aktivitas seismik dalam satu dashboard interaktif.
            </p>
            <div class="hero-meta">
                <span class="hero-pill">🌐 Cakupan global</span>
                <span class="hero-pill">📡 Sumber: USGS</span>
                <span class="hero-pill">📊 Data GeoJSON</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    # ================================================================
    # 5. KPI
    # ================================================================
    st.markdown(
        '<div class="section-kicker">At a glance</div>'
        '<div class="section-heading">Ringkasan Aktivitas Gempa</div>',
        unsafe_allow_html=True,
    )

    idx_max = dff["mag"].idxmax()
    wilayah_top = dff["wilayah"].value_counts()
    jumlah_kejadian = len(dff)

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        st.markdown(
            kartu_kpi(
                "🌐 Total Kejadian",
                f"{jumlah_kejadian:,}",
                "Gempa sesuai filter aktif",
            ),
            unsafe_allow_html=True,
        )

    with k2:
        st.markdown(
            kartu_kpi(
                "〰️ Magnitudo Tertinggi",
                f"M {dff.loc[idx_max, 'mag']:.1f}",
                escape(str(dff.loc[idx_max, "place"])),
            ),
            unsafe_allow_html=True,
        )

    with k3:
        st.markdown(
            kartu_kpi(
                "📍 Rata-rata Kedalaman",
                f"{dff['depth'].mean():.1f} km",
                "Kedalaman hiposenter rata-rata",
            ),
            unsafe_allow_html=True,
        )

    with k4:
        st.markdown(
            kartu_kpi(
                "🧭 Wilayah Paling Aktif",
                escape(str(wilayah_top.index[0])),
                f"{wilayah_top.iloc[0]:,} kejadian",
            ),
            unsafe_allow_html=True,
        )

    st.write("")

    # ================================================================
    # 8. INSIGHT DAN REKOMENDASI
    # ================================================================
    st.markdown(
        '<div class="section-kicker">What the data tells us</div>'
        '<div class="section-heading">Insight & Rekomendasi</div>',
        unsafe_allow_html=True,
    )

    tren = dff.groupby("tanggal").size().reset_index(name="jumlah")
    hari_puncak = tren.loc[tren["jumlah"].idxmax()]
    n_kuat = int((dff["mag"] >= 6).sum())
    persen_dangkal = float((dff["depth"] < 70).mean() * 100)

    st.markdown(
        f"""
        <div class="insight-box">
            <b>Temuan utama:</b> Pada periode <i>{pilihan}</i> tercatat
            <b>{len(dff):,}</b> kejadian gempa setelah filter diterapkan.
            Wilayah dengan kejadian terbanyak adalah
            <b>{escape(str(wilayah_top.index[0]))}</b>, sedangkan aktivitas harian tertinggi
            terjadi pada <b>{hari_puncak['tanggal']}</b>
            dengan <b>{int(hari_puncak['jumlah'])}</b> kejadian.
            Sebanyak <b>{persen_dangkal:.1f}%</b> gempa pada data terpilih
            memiliki kedalaman kurang dari 70 km, dan terdapat
            <b>{n_kuat}</b> gempa dengan magnitudo M ≥ 6.
            <br><br>
            <b>Rekomendasi:</b> Informasi seismik dapat digunakan sebagai bahan
            edukasi dan peningkatan kesiapsiagaan. Wilayah rawan perlu
            memperhatikan standar bangunan tahan gempa, jalur evakuasi,
            serta arahan dari otoritas kebencanaan setempat.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    st.subheader("🔥 5 Gempa Terkuat")
    for _, g in dff.nlargest(5, "mag").iterrows():
        persen = min(max(g["mag"] / 10, 0.0), 1.0) * 100
        st.markdown(
            f"""
            <div class="top-row">
                <div class="top-label"><b>M {g['mag']:.1f}</b> — {escape(str(g['place']))}</div>
                <div class="top-track"><div class="top-fill" style="width:{persen:.0f}%"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ================================================================
# HALAMAN: ANALISIS
# ================================================================
def analisis():
    # ================================================================
    # 6. VISUALISASI TREN DAN PERINGKAT WILAYAH
    # ================================================================
    st.markdown(
        '<div class="section-kicker">Explore the patterns</div>'
        '<div class="section-heading">Analisis Aktivitas Seismik</div>'
        '<div class="section-note">Bandingkan tren kejadian harian dan wilayah yang paling aktif.</div>',
        unsafe_allow_html=True,
    )

    kol_a, kol_b = st.columns(2)

    with kol_a:
        with st.container(border=True):
            tren = dff.groupby("tanggal").size().reset_index(name="jumlah")
            fig1 = px.line(
                tren,
                x="tanggal",
                y="jumlah",
                markers=True,
                title="Tren Jumlah Gempa per Hari",
                labels={"tanggal": "Tanggal", "jumlah": "Jumlah gempa"},
            )
            fig1.update_traces(
                line_color=AKSEN,
                line_width=3,
                marker=dict(size=7, color=BIRU),
                fill="tozeroy",
                fillcolor="rgba(85,191,165,0.12)",
            )
            st.plotly_chart(rapikan(fig1), width="stretch")

    with kol_b:
        with st.container(border=True):
            top10 = wilayah_top.head(10).sort_values().reset_index()
            top10.columns = ["wilayah", "jumlah"]
            fig2 = px.bar(
                top10,
                x="jumlah",
                y="wilayah",
                orientation="h",
                title="10 Wilayah dengan Gempa Terbanyak",
                labels={"jumlah": "Jumlah gempa", "wilayah": ""},
                color="jumlah",
                color_continuous_scale=["#CDEFE5", "#78C8B0", "#438FB7"],
            )
            fig2.update_layout(coloraxis_showscale=False)
            fig2.update_traces(marker_line_width=0)
            st.plotly_chart(rapikan(fig2), width="stretch")

    c1, c2 = st.columns(2)

    fig = px.histogram(
        dff,
        x="mag",
        nbins=30,
        color="kategori",
        color_discrete_map=WARNA_KATEGORI,
        title="Distribusi Magnitudo",
        labels={"mag": "Magnitudo"},
    )
    c1.plotly_chart(rapikan(fig), width="stretch")

    jumlah_kat = dff["kategori"].value_counts().reset_index()
    fig = px.pie(
        jumlah_kat,
        names="kategori",
        values="count",
        hole=0.6,
        color="kategori",
        color_discrete_map=WARNA_KATEGORI,
        title="Proporsi Kategori",
    )
    c2.plotly_chart(rapikan(fig), width="stretch")

    fig = px.scatter(
        dff,
        x="mag",
        y="depth",
        color="kategori",
        color_discrete_map=WARNA_KATEGORI,
        hover_name="place",
        title="Magnitudo vs Kedalaman",
        labels={"mag": "Magnitudo", "depth": "Kedalaman (km)"},
    )
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(rapikan(fig), width="stretch")


# ================================================================
# HALAMAN: PETA
# ================================================================
def peta():
    st.subheader("🗺️ Peta Persebaran Gempa")
    mode = st.radio("Tampilan peta", ["Globe 3D", "Peta datar", "Heatmap"], horizontal=True)

    if mode == "Heatmap":
        fig = px.density_map(
            dff,
            lat="lat",
            lon="lon",
            z="mag",
            radius=12,
            zoom=0.7,
            map_style="carto-positron",
            color_continuous_scale=["#E1F1F8", "#78C8B0", "#438FB7", "#285F86"],
            hover_name="place",
        )
    else:
        fig = px.scatter_geo(
            dff,
            lat="lat",
            lon="lon",
            size="ukuran",
            color="kategori",
            color_discrete_map=WARNA_KATEGORI,
            hover_name="place",
            hover_data={
                "mag": ":.1f",
                "depth": ":.1f",
                "ukuran": False,
                "lat": False,
                "lon": False,
            },
            projection="orthographic" if mode == "Globe 3D" else "natural earth",
        )
        # Warna peta mengikuti tema terang dari app.py
        fig.update_geos(
            showland=True,
            landcolor="#EAF3F5",
            showocean=True,
            oceancolor="#E1F1F8",
            showcountries=True,
            countrycolor="#B7D1DC",
            bgcolor="rgba(0,0,0,0)",
            showframe=False,
        )
        fig.update_traces(marker=dict(opacity=0.82, line=dict(width=0.5, color="#FFFFFF")))
        if mode == "Globe 3D":
            st.caption("Seret globe untuk memutarnya.")
            fig.update_geos(projection_rotation=dict(lon=118, lat=0))

    fig.update_layout(height=620)
    with st.container(border=True):
        st.plotly_chart(rapikan(fig), width="stretch")


# ================================================================
# HALAMAN: DATA (PAGINATION 15 BARIS)
# ================================================================
PER_HALAMAN = 15


def data():
    st.subheader("📋 Data Kejadian Gempa")

    tampil = dff[["waktu", "mag", "kategori", "depth", "place", "wilayah", "tsunami", "url"]]
    tampil = tampil.sort_values("waktu", ascending=False)
    tampil.columns = [
        "Waktu (UTC)", "Magnitudo", "Kategori", "Kedalaman (km)", "Lokasi",
        "Wilayah", "Indikator Tsunami USGS", "Tautan USGS",
    ]

    cari = st.text_input("🔎 Cari lokasi", placeholder="contoh: Indonesia")
    if cari:
        tampil = tampil[tampil["Lokasi"].str.contains(cari, case=False, regex=False)]

    total_data = len(tampil)
    total_hal = max(1, -(-total_data // PER_HALAMAN))  # pembulatan ke atas

    # Kembali ke halaman 1 jika pencarian / filter berubah
    tanda = (cari, total_data, pilihan, tuple(rentang_mag), tuple(kategori_pilih))
    if st.session_state.get("hal_tanda") != tanda:
        st.session_state["hal_tanda"] = tanda
        st.session_state["hal"] = 1
    st.session_state["hal"] = min(max(int(st.session_state.get("hal", 1)), 1), total_hal)

    def ke_halaman(nomor):
        st.session_state["hal"] = nomor

    hal = st.session_state["hal"]
    awal = (hal - 1) * PER_HALAMAN
    potong = tampil.iloc[awal:awal + PER_HALAMAN]

    st.dataframe(
        potong,
        width="stretch",
        hide_index=True,
        height=35 * (len(potong) + 1) + 3,
        column_config={"Tautan USGS": st.column_config.LinkColumn(display_text="Buka")},
    )

    # Kontrol pagination
    b1, b2, b3, b4, b5 = st.columns([1, 1, 1.4, 1, 1])
    b1.button("⏮ Awal", on_click=ke_halaman, args=(1,), disabled=hal <= 1,
              width="stretch", key="pg_awal")
    b2.button("◀ Sebelumnya", on_click=ke_halaman, args=(hal - 1,), disabled=hal <= 1,
              width="stretch", key="pg_prev")
    b3.number_input("Halaman", min_value=1, max_value=total_hal, step=1,
                    key="hal", label_visibility="collapsed")
    b4.button("Berikutnya ▶", on_click=ke_halaman, args=(hal + 1,), disabled=hal >= total_hal,
              width="stretch", key="pg_next")
    b5.button("Akhir ⏭", on_click=ke_halaman, args=(total_hal,), disabled=hal >= total_hal,
              width="stretch", key="pg_akhir")

    nomor_awal = awal + 1 if len(potong) else 0
    st.caption(
        f"Halaman {hal} dari {total_hal} · Menampilkan {nomor_awal}–{awal + len(potong)} "
        f"dari {total_data:,} kejadian ({PER_HALAMAN} baris per halaman)."
    )

    st.download_button(
        "⬇️ Download semua hasil (CSV)",
        tampil.to_csv(index=False).encode("utf-8-sig"),
        "data_gempa_usgs.csv",
        "text/csv",
    )


# ================================================================
# HALAMAN: MITIGASI
# ================================================================
def mitigasi():
    st.subheader("🛟 Panduan Mitigasi Gempa")
    a, b, c = st.tabs(["Sebelum", "Saat gempa", "Sesudah"])
    a.markdown(
        "- Kenali jalur evakuasi dan titik kumpul.\n"
        "- Siapkan tas siaga: air, makanan, obat, senter.\n"
        "- Ikat atau tempelkan perabot tinggi ke dinding."
    )
    b.markdown(
        "- Merunduk, berlindung di bawah meja kokoh, dan berpegangan.\n"
        "- Jauhi kaca dan benda yang bisa jatuh.\n"
        "- Jangan memakai lift. Jika di pantai dan guncangan kuat atau lama, segera ke tempat tinggi."
    )
    c.markdown(
        "- Waspadai gempa susulan.\n"
        "- Periksa luka serta kebocoran gas dan listrik.\n"
        "- Ikuti informasi resmi BMKG dan BPBD."
    )
    st.link_button("Buka situs BMKG", "https://www.bmkg.go.id")


# ================================================================
# ROUTING HALAMAN
# ================================================================
if menu.endswith("Mitigasi"):
    mitigasi()
else:
    if dff.empty:
        st.warning(
            "Tidak ada data untuk kombinasi filter ini. "
            "Silakan longgarkan rentang magnitudo atau pilih kategori lain."
        )
        st.stop()

    {"Beranda": beranda, "Peta": peta, "Analisis": analisis, "Data": data}[menu.split(" ", 1)[1]]()

# ================================================================
# 10. FOOTER
# ================================================================
st.markdown("---")
st.markdown(
    """
    <div style="text-align:center; color:#7793A2; padding:8px 0 2px 0;">
        <b>🌍 EARTHQUAKE MONITORING DASHBOARD</b><br>
        Data source: USGS Earthquake Hazards Program ·
        Educational Final Project
    </div>
    """,
    unsafe_allow_html=True,
)
