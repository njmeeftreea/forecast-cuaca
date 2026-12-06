import textwrap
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

# 1. CSS Kustom untuk Meniru Gaya Visual UI Modern (Navy & Soft Gray Cards)
st.markdown(
    textwrap.dedent("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .stApp {
        background-color: #eef2f7;
    }

    /* Hilangkan padding bawaan atas agar menyatu rapi */
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 1.5rem;
        padding-left: 2rem;
        padding-right: 2rem;
        max-width: 1440px;
    }

    /* Banner Hero Biru Tua (Kiri Atas) */
    .hero-banner {
        background: linear-gradient(135deg, #0b1947 0%, #172e78 55%, #2344a3 100%);
        border-radius: 20px;
        padding: 26px 30px;
        color: #ffffff;
        box-shadow: 0 10px 25px rgba(13, 27, 76, 0.16);
        margin-bottom: 16px;
        position: relative;
    }
    .hero-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.95rem;
        color: #cbd5e1;
        margin-bottom: 14px;
    }
    .hero-badge {
        background: rgba(255, 255, 255, 0.14);
        padding: 5px 14px;
        border-radius: 999px;
        font-size: 0.82rem;
        color: #ffffff;
        font-weight: 500;
    }
    .hero-metric {
        font-size: 2.85rem;
        font-weight: 700;
        line-height: 1.1;
        letter-spacing: -0.02em;
        margin: 0;
    }
    .hero-subdate {
        font-size: 0.84rem;
        color: #cbd5e1;
        margin-top: 6px;
        margin-bottom: 18px;
    }
    .hero-bottom {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
    }
    .hero-status-label {
        font-size: 0.78rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .hero-status-val {
        font-size: 1.25rem;
        font-weight: 600;
        margin-top: 2px;
    }
    .hero-status-desc {
        font-size: 0.82rem;
        color: #cbd5e1;
        margin-top: 2px;
    }

    /* Kartu Putih Membulat */
    .white-card {
        background: #ffffff;
        border-radius: 18px;
        padding: 18px 20px 10px 20px;
        box-shadow: 0 4px 18px rgba(15, 23, 42, 0.04);
        margin-bottom: 16px;
    }
    .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 6px;
    }
    .card-title {
        font-size: 1.02rem;
        font-weight: 700;
        color: #0f172a;
    }
    .card-sub {
        font-size: 0.8rem;
        color: #64748b;
        font-weight: 500;
    }

    /* Panel Kanan Biru Gelap */
    div[data-testid="column"]:nth-of-type(2) > div {
        background: linear-gradient(180deg, #0a1640 0%, #112463 100%);
        border-radius: 22px;
        padding: 22px 20px;
        color: #ffffff;
        box-shadow: 0 12px 28px rgba(10, 22, 64, 0.22);
    }

    .right-center {
        text-align: center;
        padding: 8px 0 14px 0;
    }
    .right-big-temp {
        font-size: 2.5rem;
        font-weight: 700;
        color: #ffffff;
        margin: 4px 0;
    }
    .right-cond {
        font-size: 0.95rem;
        color: #cbd5e1;
        margin-bottom: 14px;
    }
    .right-stats {
        display: flex;
        justify-content: space-around;
        background: rgba(255, 255, 255, 0.07);
        border-radius: 12px;
        padding: 10px 8px;
        font-size: 0.83rem;
        color: #e2e8f0;
        margin-bottom: 18px;
    }
    .forecast-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 6px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }
    .forecast-row:last-child {
        border-bottom: none;
    }
    .fc-day {
        font-size: 0.86rem;
        font-weight: 600;
        color: #ffffff;
    }
    .fc-desc {
        font-size: 0.74rem;
        color: #94a3b8;
    }
    .fc-val {
        font-size: 0.92rem;
        font-weight: 700;
        color: #ffffff;
        border-left: 1px solid rgba(255, 255, 255, 0.2);
        padding-left: 12px;
    }
    .bottom-pill {
        margin-top: 18px;
        background: rgba(255, 255, 255, 0.12);
        border-radius: 999px;
        padding: 10px 16px;
        text-align: center;
        font-size: 0.8rem;
        color: #e2e8f0;
    }

    /* Styling Radio Button menjadi Pill Tabs di Panel Kanan */
    div[data-testid="column"]:nth-of-type(2) .stRadio > div {
        flex-direction: row;
        justify-content: space-between;
        background: rgba(255, 255, 255, 0.08);
        padding: 4px;
        border-radius: 999px;
    }
    div[data-testid="column"]:nth-of-type(2) .stRadio label {
        color: #cbd5e1 !important;
        font-size: 0.8rem !important;
        padding: 4px 10px;
    }
    </style>
    """),
    unsafe_allow_html=True,
)

# 2. Muat Dataset
@st.cache_data
def load_data():
    df_fc = pd.read_csv("output_forecast_tableau.csv", parse_dates=["tanggal"])
    df_eval = pd.read_csv("tabel_evaluasi_model_4kota.csv")
    return df_fc, df_eval

df_fc, df_eval = load_data()

def ikon_status(status):
    if "Baik" in status:
        return "☀️"
    elif "Sedang" in status:
        return "⛅"
    elif "Sensitif" in status:
        return "🌥️"
    return "🌫️"

# 3. Tata Letak Utama 2 Kolom (Kiri: Kanvas Utama, Kanan: Panel Gelap)
col_left, col_right = st.columns([2.55, 1.0], gap="large")

with col_left:
    # Baris kontrol filter kota yang ringkas di atas
    f_col1, f_col2 = st.columns([2.2, 1])
    with f_col1:
        st.markdown("### Air Quality Statistical Forecasting")
    with f_col2:
        kota_pilihan = st.selectbox(
            "Pilih Kota",
            options=sorted(df_fc["kota"].unique()),
            index=3,  # Default Surabaya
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
    hero_html = textwrap.dedent(f"""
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
            <div style="font-size: 3.2rem; line-height: 1;">{ikon_status(status_dom)}</div>
        </div>
    </div>
    """)
    st.markdown(hero_html, unsafe_allow_html=True)

    # B. Kartu Tengah: Grafik Garis Aktual vs Prediksi + 95% CI
    st.markdown(
        f'<div class="white-card"><div class="card-header"><span class="card-title">Daily PM2.5 Forecast (Aktual vs Prediksi)</span><span class="card-sub">Showing: {kota_pilihan}</span></div>',
        unsafe_allow_html=True,
    )

    fig_line = go.Figure()
    fig_line.add_trace(
        go.Scatter(
            x=df_akt["tanggal"],
            y=df_akt["pm25_nilai"],
            mode="lines",
            name="Aktual (60 Hari Terakhir)",
            line=dict(color="#1d3587", width=2.3),
        )
    )

    df_pred_conn = pd.concat([df_akt.tail(1), df_pred], ignore_index=True)
    fig_line.add_trace(
        go.Scatter(
            x=pd.concat([df_pred["tanggal"], df_pred["tanggal"][::-1]]),
            y=pd.concat([df_pred["ci_atas"], df_pred["ci_bawah"][::-1]]),
            fill="toself",
            fillcolor="rgba(99, 132, 235, 0.16)",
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
            line=dict(color="#4f73df", width=2.4, dash="dot"),
            marker=dict(size=5, color="#1d3587"),
        )
    )
    fig_line.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=245,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(showgrid=True, gridcolor="#f1f5f9", title=""),
        yaxis=dict(showgrid=True, gridcolor="#f1f5f9", title="µg/m³"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=11)),
        hovermode="x unified",
    )
    st.plotly_chart(fig_line, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # C. Dua Kartu Bawah Sejajar (Kiri: Perbandingan Error Model, Kanan: Peta 4 Kota)
    b_left, b_right = st.columns(2, gap="medium")

    with b_left:
        st.markdown(
            '<div class="white-card"><div class="card-header"><span class="card-title">Evaluasi Error Model</span><span class="card-sub">RMSE vs MAE</span></div>',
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
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=215,
            margin=dict(l=5, r=5, t=10, b=5),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10)),
        )
        st.plotly_chart(fig_bar, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with b_right:
        st.markdown(
            '<div class="white-card"><div class="card-header"><span class="card-title">Peta Sebaran 4 Kota</span><span class="card-sub">Interactive Map</span></div>',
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
            color_continuous_scale=["#60a5fa", "#fbbf24", "#ef4444"],
            size_max=22,
            zoom=4.8,
            center={"lat": -6.95, "lon": 109.8},
            map_style="carto-positron",
        )
        fig_map.update_layout(
            height=215,
            margin=dict(l=0, r=0, t=5, b=0),
            coloraxis_colorbar=dict(title="PM2.5", thickness=10, len=0.75),
        )
        st.plotly_chart(fig_map, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

# 4. Panel Samping Kanan (Dark Navy Sidebar)
with col_right:
    hari_pertama = df_pred.iloc[0]
    ikon_utama = ikon_status(hari_pertama["status_kualitas"])

    right_top_html = textwrap.dedent(f"""
    <div class="right-center">
        <div style="font-size: 3.1rem; line-height: 1.1;">{ikon_utama}</div>
        <div class="right-big-temp">{hari_pertama['pm25_nilai']:.1f} µg/m³</div>
        <div class="right-cond">{hari_pertama['status_kualitas']}</div>
        <div class="right-stats">
            <div>💨 Wind &nbsp;|&nbsp; <b>{hari_pertama['kecepatan_angin']:.1f} km/h</b></div>
            <div>💧 Rain &nbsp;|&nbsp; <b>{hari_pertama['curah_hujan']:.1f} mm</b></div>
        </div>
    </div>
    <div style="font-weight: 600; font-size: 0.98rem; margin-bottom: 8px;">Daily Forecast</div>
    """)
    st.markdown(right_top_html, unsafe_allow_html=True)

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
        ico = ikon_status(r["status_kualitas"])
        rows_html += textwrap.dedent(f"""
        <div class="forecast-row">
            <div style="display:flex; align-items:center; gap:10px;">
                <span style="font-size:1.35rem;">{ico}</span>
                <div>
                    <div class="fc-day">{tgl_str}</div>
                    <div class="fc-desc">{r['status_kualitas']}</div>
                </div>
            </div>
            <div class="fc-val">{r['pm25_nilai']:.1f}</div>
        </div>
        """)

    st.markdown(f'<div style="max-height: 360px; overflow-y: auto; margin-top: 8px;">{rows_html}</div>', unsafe_allow_html=True)

    footer_html = textwrap.dedent(f"""
    <div class="bottom-pill">
        🏆 {best_row['Model']} • MAPE {best_row['MAPE (%)']:.2f}%
    </div>
    """)
    st.markdown(footer_html, unsafe_allow_html=True)
