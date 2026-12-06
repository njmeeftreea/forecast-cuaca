import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Air Quality Forecasting Dashboard",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# 1. CSS Kustom: Memaksa Tema Terang, Kartu Putih Rapi, dan Panel Kanan Navy
st.markdown(
"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

/* Latar belakang utama abu-abu lembut */
.stApp, [data-testid="stAppViewContainer"] {
    background-color: #eef2f7 !important;
    color: #0f172a !important;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

.block-container {
    padding-top: 2.2rem !important;
    padding-bottom: 1.5rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 1440px;
}

/* Styling Dropdown Kota agar Putih Bersih */
div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #0f172a !important;
    border-radius: 12px !important;
    border: 1px solid #cbd5e1 !important;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
}
div[data-baseweb="select"] span {
    color: #0f172a !important;
    font-weight: 600 !important;
}

/* Banner Hero Biru Tua (Kiri Atas) */
.hero-banner {
    background: linear-gradient(135deg, #0b1947 0%, #172e78 55%, #2344a3 100%);
    border-radius: 20px;
    padding: 24px 28px;
    color: #ffffff;
    box-shadow: 0 10px 25px rgba(13, 27, 76, 0.16);
    margin-bottom: 16px;
}
.hero-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.92rem;
    color: #cbd5e1;
    margin-bottom: 10px;
}
.hero-badge {
    background: rgba(255, 255, 255, 0.15);
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 0.82rem;
    color: #ffffff;
    font-weight: 500;
}
.hero-metric {
    font-size: 2.75rem;
    font-weight: 700;
    line-height: 1.1;
    color: #ffffff;
    margin: 0;
}
.hero-subdate {
    font-size: 0.83rem;
    color: #cbd5e1;
    margin-top: 6px;
    margin-bottom: 16px;
}
.hero-bottom {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
}
.hero-status-label {
    font-size: 0.75rem;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.hero-status-val {
    font-size: 1.22rem;
    font-weight: 700;
    color: #ffffff;
    margin-top: 2px;
}
.hero-status-desc {
    font-size: 0.82rem;
    color: #cbd5e1;
    margin-top: 3px;
}

/* Mengubah st.container(border=True) menjadi Kartu Putih Membulat */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #ffffff !important;
    border-radius: 18px !important;
    border: none !important;
    box-shadow: 0 4px 18px rgba(15, 23, 42, 0.05) !important;
    padding: 14px 18px 8px 18px !important;
    margin-bottom: 14px !important;
}

.card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 4px;
}
.card-title {
    font-size: 1.0rem;
    font-weight: 700;
    color: #0f172a;
}
.card-sub {
    font-size: 0.78rem;
    color: #64748b;
    font-weight: 500;
}

/* Panel Kanan Biru Gelap (Menggunakan :has agar kompatibel semua versi Streamlit) */
div[data-testid="stColumn"]:has(#right-navy-anchor),
div[data-testid="column"]:has(#right-navy-anchor) {
    background: linear-gradient(180deg, #0a1640 0%, #112463 100%) !important;
    border-radius: 22px !important;
    padding: 22px 20px !important;
    color: #ffffff !important;
    box-shadow: 0 12px 28px rgba(10, 22, 64, 0.22) !important;
}

.right-center {
    text-align: center;
    padding: 4px 0 12px 0;
}
.right-big-val {
    font-size: 2.35rem;
    font-weight: 700;
    color: #ffffff;
    margin: 6px 0 2px 0;
}
.right-cond {
    font-size: 0.92rem;
    color: #cbd5e1;
    margin-bottom: 14px;
}
.right-stats {
    display: flex;
    justify-content: space-around;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 10px 8px;
    font-size: 0.82rem;
    color: #e2e8f0;
    margin-bottom: 16px;
}

/* Styling Radio Button menjadi Pill Tabs di Panel Kanan */
div[data-testid="stColumn"]:has(#right-navy-anchor) .stRadio > div,
div[data-testid="column"]:has(#right-navy-anchor) .stRadio > div {
    flex-direction: row !important;
    justify-content: space-between !important;
    background: rgba(255, 255, 255, 0.09) !important;
    padding: 5px 8px !important;
    border-radius: 999px !important;
}
div[data-testid="stColumn"]:has(#right-navy-anchor) .stRadio label p,
div[data-testid="column"]:has(#right-navy-anchor) .stRadio label p {
    color: #ffffff !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
}

.forecast-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 9px 4px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}
.forecast-row:last-child {
    border-bottom: none;
}
.fc-day {
    font-size: 0.85rem;
    font-weight: 600;
    color: #ffffff;
}
.fc-desc {
    font-size: 0.73rem;
    color: #94a3b8;
}
.fc-val {
    font-size: 0.92rem;
    font-weight: 700;
    color: #ffffff;
    border-left: 1px solid rgba(255, 255, 255, 0.22);
    padding-left: 12px;
}
.bottom-pill {
    margin-top: 16px;
    background: rgba(255, 255, 255, 0.12);
    border-radius: 999px;
    padding: 10px 14px;
    text-align: center;
    font-size: 0.79rem;
    color: #e2e8f0;
    font-weight: 500;
}
</style>
""",
unsafe_allow_html=True,
)

# 2. Muat Dataset
@st.cache_data
def load_data():
    df_fc = pd.read_csv("output_forecast_tableau.csv", parse_dates=["tanggal"])
    df_eval = pd.read_csv("tabel_evaluasi_model_4kota.csv")
    return df_fc, df_eval

df_fc, df_eval = load_data()

# Ikon SVG Vektor Tajam (Pengganti Emoji)
def svg_ikon(status, size=36):
    if "Baik" in status:
        return f'<svg width="{size}" height="{size}" viewBox="0 0 64 64"><circle cx="32" cy="32" r="14" fill="#fbbf24"/><g stroke="#fbbf24" stroke-width="4" stroke-linecap="round"><line x1="32" y1="6" x2="32" y2="12"/><line x1="32" y1="52" x2="32" y2="58"/><line x1="6" y1="32" x2="12" y2="32"/><line x1="52" y1="32" x2="58" y2="32"/><line x1="14" y1="14" x2="18" y2="18"/><line x1="46" y1="46" x2="50" y2="50"/><line x1="14" y1="50" x2="18" y2="46"/><line x1="46" y1="18" x2="50" y2="14"/></g></svg>'
    elif "Sedang" in status:
        return f'<svg width="{size}" height="{size}" viewBox="0 0 64 64"><circle cx="24" cy="24" r="11" fill="#fbbf24"/><path d="M22 46h24a10 10 0 0 0 1-19.9A13 13 0 0 0 21.5 29 9 9 0 0 0 22 46z" fill="#e2e8f0"/></svg>'
    elif "Sensitif" in status:
        return f'<svg width="{size}" height="{size}" viewBox="0 0 64 64"><circle cx="22" cy="24" r="10" fill="#f59e0b"/><path d="M20 46h26a10 10 0 0 0 1-19.9A13 13 0 0 0 21.5 29 9 9 0 0 0 20 46z" fill="#cbd5e1"/><line x1="24" y1="52" x2="21" y2="58" stroke="#60a5fa" stroke-width="3" stroke-linecap="round"/><line x1="36" y1="52" x2="33" y2="58" stroke="#60a5fa" stroke-width="3" stroke-linecap="round"/></svg>'
    else:
        return f'<svg width="{size}" height="{size}" viewBox="0 0 64 64"><path d="M18 42h28a10 10 0 0 0 1-19.9A13 13 0 0 0 21.5 25 9 9 0 0 0 18 42z" fill="#94a3b8"/><line x1="16" y1="48" x2="48" y2="48" stroke="#cbd5e1" stroke-width="3.5" stroke-linecap="round"/><line x1="22" y1="54" x2="42" y2="54" stroke="#94a3b8" stroke-width="3.5" stroke-linecap="round"/></svg>'

# 3. Tata Letak Utama 2 Kolom
col_left, col_right = st.columns([2.55, 1.0], gap="large")

with col_left:
    # Baris Judul Atas & Pemilih Kota
    hdr1, hdr2 = st.columns([2.3, 1.0])
    with hdr1:
        st.markdown(
            '<div style="font-size:1.38rem; font-weight:700; color:#0f172a; padding-top:4px;">Air Quality Statistical Forecasting</div>',
            unsafe_allow_html=True,
        )
    with hdr2:
        kota_pilihan = st.selectbox(
            "Pilih Kota",
            options=sorted(df_fc["kota"].unique()),
            index=3,  # Default: Surabaya
            label_visibility="collapsed",
        )

    df_kota = df_fc[df_fc["kota"] == kota_pilihan].sort_values("tanggal")
    df_akt = df_kota[df_kota["tipe_data"] == "Aktual"].tail(60)
    df_pred = df_kota[df_kota["tipe_data"] == "Prediksi"]
    df_eval_kota = df_eval[df_eval["Kota"] == kota_pilihan]

    mean_pred = df_pred["pm25_nilai"].mean()
    status_dom = df_pred["status_kualitas"].mode()[0]
    mape_val = df_pred["mape_sarimax"].iloc[0]
    best_row = df_eval_kota.loc[df_eval_kota["RMSE"].idxmin()]

    # A. Hero Banner Card
    st.markdown(
f"""
<div class="hero-banner">
    <div class="hero-top">
        <span>Proyeksi Rata-Rata PM2.5 (30 Hari ke Depan)</span>
        <span class="hero-badge">📍 {kota_pilihan}, Indonesia</span>
    </div>
    <div class="hero-metric">{mean_pred:.2f} µg/m³</div>
    <div class="hero-subdate">Periode Peramalan: 01 Desember – 30 Desember 2026</div>
    <div class="hero-bottom">
        <div>
            <div class="hero-status-label">Status Udara Dominan</div>
            <div class="hero-status-val">{status_dom}</div>
            <div class="hero-status-desc">Model: Harmonic SARIMAX • MAPE: {mape_val:.2f}% • Best RMSE: {best_row['RMSE']:.2f}</div>
        </div>
        <div>{svg_ikon(status_dom, size=56)}</div>
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

    # B. Kartu Tengah: Grafik Garis Aktual vs Prediksi + 95% CI
    with st.container(border=True):
        st.markdown(
            f'<div class="card-header"><span class="card-title">Daily PM2.5 Forecast (Aktual vs Prediksi)</span><span class="card-sub">Showing: {kota_pilihan}</span></div>',
            unsafe_allow_html=True,
        )

        fig_line = go.Figure()
        fig_line.add_trace(
            go.Scatter(
                x=df_akt["tanggal"],
                y=df_akt["pm25_nilai"],
                mode="lines",
                name="Aktual (60 Hari Terakhir)",
                line=dict(color="#1d3587", width=2.4),
            )
        )

        df_pred_conn = pd.concat([df_akt.tail(1), df_pred], ignore_index=True)
        fig_line.add_trace(
            go.Scatter(
                x=pd.concat([df_pred["tanggal"], df_pred["tanggal"][::-1]]),
                y=pd.concat([df_pred["ci_atas"], df_pred["ci_bawah"][::-1]]),
                fill="toself",
                fillcolor="rgba(99, 132, 235, 0.18)",
                line=dict(color="rgba(255,255,255,0)"),
                hoverinfo="skip",
                name="95% Confidence Interval",
            )
        )
        fig_line.add_trace(
            go.Scatter(
                x=df_pred_conn["tanggal"],
                y=df_pred_conn["pm25_nilai"],
                mode="lines+markers",
                name="Prediksi (Des 2026)",
                line=dict(color="#4f73df", width=2.5, dash="dot"),
                marker=dict(size=5, color="#1d3587"),
            )
        )
        fig_line.update_layout(
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            font=dict(color="#1e293b", size=11),
            height=245,
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(showgrid=True, gridcolor="#e2e8f0", tickfont=dict(color="#475569")),
            yaxis=dict(showgrid=True, gridcolor="#e2e8f0", title="µg/m³", tickfont=dict(color="#475569")),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                font=dict(color="#1e293b", size=11),
            ),
            hovermode="x unified",
        )
        st.plotly_chart(fig_line, use_container_width=True, config={"displayModeBar": False})

    # C. Dua Kartu Bawah Sejajar
    b_left, b_right = st.columns(2, gap="medium")

    with b_left:
        with st.container(border=True):
            st.markdown(
                '<div class="card-header"><span class="card-title">Evaluasi Error Model</span><span class="card-sub">RMSE vs MAE</span></div>',
                unsafe_allow_html=True,
            )
            label_pendek = {
                "Seasonal Naive (s=7)": "S-Naive",
                "Holt-Winters Seasonal": "Holt-Winters",
                "SARIMA(1,0,1)(1,0,1)[7]": "SARIMA",
                "Harmonic SARIMAX": "SARIMAX",
            }
            df_bar = df_eval_kota.copy()
            df_bar["Model_Short"] = df_bar["Model"].map(label_pendek).fillna(df_bar["Model"])

            fig_bar = go.Figure(
                data=[
                    go.Bar(name="RMSE", x=df_bar["Model_Short"], y=df_bar["RMSE"], marker_color="#1d3587"),
                    go.Bar(name="MAE", x=df_bar["Model_Short"], y=df_bar["MAE"], marker_color="#93a8f4"),
                ]
            )
            fig_bar.update_layout(
                barmode="group",
                paper_bgcolor="#ffffff",
                plot_bgcolor="#ffffff",
                font=dict(color="#1e293b", size=11),
                height=220,
                margin=dict(l=5, r=5, t=10, b=5),
                xaxis=dict(showgrid=False, tickfont=dict(color="#334155")),
                yaxis=dict(showgrid=True, gridcolor="#e2e8f0", tickfont=dict(color="#475569")),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    font=dict(color="#1e293b", size=10),
                ),
            )
            st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})

    with b_right:
        with st.container(border=True):
            st.markdown(
                '<div class="card-header"><span class="card-title">Peta Sebaran 4 Kota</span><span class="card-sub">Pulau Jawa</span></div>',
                unsafe_allow_html=True,
            )
            df_map = (
                df_fc[df_fc["tipe_data"] == "Prediksi"]
                .groupby(["kota", "latitude", "longitude"], as_index=False)["pm25_nilai"]
                .mean()
                .round(2)
            )
            fig_map = px.scatter_map(
                df_map,
                lat="latitude",
                lon="longitude",
                size="pm25_nilai",
                color="pm25_nilai",
                hover_name="kota",
                color_continuous_scale=["#3b82f6", "#f59e0b", "#ef4444"],
                size_max=22,
                zoom=4.2,
                center={"lat": -6.95, "lon": 109.7},
                map_style="carto-positron",
            )
            fig_map.update_layout(
                paper_bgcolor="#ffffff",
                font=dict(color="#1e293b", size=10),
                height=220,
                margin=dict(l=0, r=0, t=5, b=0),
                coloraxis_colorbar=dict(
                    title=dict(text="PM2.5", font=dict(color="#1e293b", size=10)),
                    tickfont=dict(color="#1e293b", size=9),
                    thickness=10,
                    len=0.78,
                    bgcolor="rgba(255,255,255,0.9)",
                ),
            )
            st.plotly_chart(fig_map, use_container_width=True, config={"displayModeBar": False})

# 4. Panel Samping Kanan (Dark Navy Sidebar)
with col_right:
    hari_pertama = df_pred.iloc[0]

    st.markdown(
f"""
<div id="right-navy-anchor"></div>
<div class="right-center">
    <div>{svg_ikon(hari_pertama['status_kualitas'], size=54)}</div>
    <div class="right-big-val">{hari_pertama['pm25_nilai']:.1f} µg/m³</div>
    <div class="right-cond">{hari_pertama['status_kualitas']}</div>
    <div class="right-stats">
        <div>💨 Wind &nbsp;|&nbsp; <b>{hari_pertama['kecepatan_angin']:.1f} km/h</b></div>
        <div>💧 Rain &nbsp;|&nbsp; <b>{hari_pertama['curah_hujan']:.1f} mm</b></div>
    </div>
</div>
<div style="font-weight: 600; font-size: 0.96rem; color: #ffffff; margin-bottom: 6px;">Daily Forecast</div>
""",
        unsafe_allow_html=True,
    )

    horizon = st.radio(
        "Horizon",
        options=["7 Days", "15 Days", "30 Days"],
        index=0,
        horizontal=True,
        label_visibility="collapsed",
    )
    jml_hari = int(horizon.split()[0])
    df_list = df_pred.head(jml_hari)

    rows_html = ""
    for _, r in df_list.iterrows():
        tgl_str = r["tanggal"].strftime("%A, %b %d")
        ico = svg_ikon(r["status_kualitas"], size=28)
        rows_html += (
            f'<div class="forecast-row">'
            f'<div style="display:flex; align-items:center; gap:10px;">'
            f'{ico}'
            f'<div><div class="fc-day">{tgl_str}</div><div class="fc-desc">{r["status_kualitas"]}</div></div>'
            f'</div>'
            f'<div class="fc-val">{r["pm25_nilai"]:.1f}</div>'
            f'</div>'
        )

    st.markdown(
        f'<div style="max-height: 350px; overflow-y: auto; margin-top: 8px; padding-right: 4px;">{rows_html}</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="bottom-pill">🏆 {best_row["Model"]} • MAPE {best_row["MAPE (%)"]:.2f}%</div>',
        unsafe_allow_html=True,
    )
