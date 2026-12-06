import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Dashboard Peramalan PM2.5 - 4 Kota Besar",
    page_icon="🌫️",
    layout="wide",
)

# 1. Muat Data
@st.cache_data
def load_data():
    df_fc = pd.read_csv("output_forecast_tableau.csv", parse_dates=["tanggal"])
    df_eval = pd.read_csv("tabel_evaluasi_model_4kota.csv")
    return df_fc, df_eval

df_fc, df_eval = load_data()

# 2. Sidebar Filter Interaktif
st.sidebar.header("Pengaturan Tampilan")
kota_terpilih = st.sidebar.selectbox(
    "Pilih Kota Analisis:",
    options=sorted(df_fc["kota"].unique()),
    index=3,  # Default: Surabaya
)

hari_historis = st.sidebar.slider(
    "Rentang Data Historis (Hari Terakhir):",
    min_value=30,
    max_value=180,
    value=90,
    step=15,
)

tampilkan_ci = st.sidebar.checkbox("Tampilkan Pita Kepercayaan 95% (CI)", value=True)
tampilkan_ambang = st.sidebar.checkbox("Tampilkan Garis Ambang Kualitas Udara", value=True)

# Filter data sesuai kota pilihan
df_kota = df_fc[df_fc["kota"] == kota_terpilih].sort_values("tanggal")
df_aktual = df_kota[df_kota["tipe_data"] == "Aktual"].tail(hari_historis)
df_pred = df_kota[df_kota["tipe_data"] == "Prediksi"]
df_eval_kota = df_eval[df_eval["Kota"] == kota_terpilih].sort_values("RMSE")

# 3. Header & Kartu KPI Utama
st.title(f"Dashboard Peramalan Kualitas Udara (PM2.5) — {kota_terpilih}")
st.caption("Model Harmonic SARIMAX (Siklus Mingguan + Gelombang Fourier Tahunan + Variabel Cuaca Open-Meteo)")

mean_pred = df_pred["pm25_nilai"].mean()
mean_aktual_30 = df_kota[df_kota["tipe_data"] == "Aktual"].tail(30)["pm25_nilai"].mean()
delta_pm = mean_pred - mean_aktual_30
status_dominan = df_pred["status_kualitas"].mode()[0]
mape_val = df_pred["mape_sarimax"].iloc[0]
mean_hujan_pred = df_pred["curah_hujan"].mean()

col1, col2, col3, col4 = st.columns(4)
col1.metric(
    label="Rata-rata Prediksi PM2.5 (30 Hari)",
    value=f"{mean_pred:.2f} µg/m³",
    delta=f"{delta_pm:+.2f} µg/m³ vs Nov 2026",
    delta_color="inverse",
)
col2.metric(label="Status Udara Dominan (Des 2026)", value=status_dominan)
col3.metric(label="Akurasi Harmonic SARIMAX (MAPE)", value=f"{mape_val:.2f}%")
col4.metric(label="Estimasi Curah Hujan Harian", value=f"{mean_hujan_pred:.2f} mm")

st.divider()

# 4. Grafik Utama: Aktual vs Prediksi + Pita 95% CI
st.subheader("Proyeksi Konsentrasi PM2.5 Harian (30 Hari ke Depan)")

fig_fc = go.Figure()

# Garis Aktual
fig_fc.add_trace(
    go.Scatter(
        x=df_aktual["tanggal"],
        y=df_aktual["pm25_nilai"],
        mode="lines",
        name="Aktual (Historis)",
        line=dict(color="#1f77b4", width=2.2),
    )
)

# Sambungkan titik terakhir aktual ke awal prediksi agar garis kontinu
df_pred_plot = pd.concat([df_aktual.tail(1), df_pred], ignore_index=True)

# Pita Kepercayaan 95%
if tampilkan_ci:
    fig_fc.add_trace(
        go.Scatter(
            x=pd.concat([df_pred["tanggal"], df_pred["tanggal"][::-1]]),
            y=pd.concat([df_pred["ci_atas"], df_pred["ci_bawah"][::-1]]),
            fill="toself",
            fillcolor="rgba(255, 127, 14, 0.18)",
            line=dict(color="rgba(255,255,255,0)"),
            hoverinfo="skip",
            name="95% Confidence Interval",
        )
    )

# Garis Prediksi
fig_fc.add_trace(
    go.Scatter(
        x=df_pred_plot["tanggal"],
        y=df_pred_plot["pm25_nilai"],
        mode="lines+markers",
        name="Prediksi (Harmonic SARIMAX)",
        line=dict(color="#ff7f0e", width=2.5, dash="dash"),
        marker=dict(size=5),
    )
)

# Garis Ambang Batas Kualitas Udara
if tampilkan_ambang:
    fig_fc.add_hline(
        y=35.0,
        line_dash="dot",
        line_color="#eab308",
        annotation_text="Batas Sedang (35 µg/m³)",
        annotation_position="top left",
    )
    fig_fc.add_hline(
        y=55.0,
        line_dash="dot",
        line_color="#ef4444",
        annotation_text="Batas Tidak Sehat (55 µg/m³)",
        annotation_position="top left",
    )

fig_fc.update_layout(
    xaxis_title="Tanggal",
    yaxis_title="Konsentrasi PM2.5 (µg/m³)",
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    height=430,
    margin=dict(l=20, r=20, t=30, b=20),
)
st.plotly_chart(fig_fc, use_container_width=True)

# 5. Baris Bawah: Peta Sebaran 4 Kota & Pengaruh Curah Hujan
kiri, kanan = st.columns([1.1, 1])

with kiri:
    st.subheader("Perbandingan Spasial Proyeksi 4 Kota")
    df_map = (
        df_fc[df_fc["tipe_data"] == "Prediksi"]
        .groupby(["kota", "latitude", "longitude"], as_index=False)
        .agg(
            rata_pm25=("pm25_nilai", "mean"),
            mape=("mape_sarimax", "first"),
        )
    )
    df_map["rata_pm25"] = df_map["rata_pm25"].round(2)

    fig_map = px.scatter_map(
        df_map,
        lat="latitude",
        lon="longitude",
        size="rata_pm25",
        color="rata_pm25",
        hover_name="kota",
        hover_data={"rata_pm25": True, "mape": True, "latitude": False, "longitude": False},
        color_continuous_scale="YlOrRd",
        size_max=28,
        zoom=5.2,
        center={"lat": -6.95, "lon": 109.8},
        map_style="open-street-map",
    )
    fig_map.update_layout(height=360, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig_map, use_container_width=True)

with kanan:
    st.subheader(f"Hubungan Curah Hujan vs. PM2.5 ({kota_terpilih})")
    df_gabung_chart = pd.concat([df_aktual.tail(30), df_pred], ignore_index=True)

    fig_wx = go.Figure()
    fig_wx.add_trace(
        go.Bar(
            x=df_gabung_chart["tanggal"],
            y=df_gabung_chart["curah_hujan"],
            name="Curah Hujan (mm)",
            marker_color="rgba(56, 189, 248, 0.55)",
            yaxis="y2",
        )
    )
    fig_wx.add_trace(
        go.Scatter(
            x=df_gabung_chart["tanggal"],
            y=df_gabung_chart["pm25_nilai"],
            name="PM2.5 (µg/m³)",
            line=dict(color="#1e293b", width=2),
        )
    )
    fig_wx.update_layout(
        yaxis=dict(title="PM2.5 (µg/m³)"),
        yaxis2=dict(title="Curah Hujan (mm)", overlaying="y", side="right", showgrid=False),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=360,
        margin=dict(l=10, r=10, t=30, b=20),
    )
    st.plotly_chart(fig_wx, use_container_width=True)

# 6. Tabel Evaluasi Komparatif Model
st.subheader(f"Evaluasi Akurasi 4 Model Statistik — {kota_terpilih}")
st.dataframe(
    df_eval_kota.style.highlight_min(subset=["RMSE", "MAE", "MAPE (%)"], color="#dcfce7"),
    use_container_width=True,
    hide_index=True,
)
