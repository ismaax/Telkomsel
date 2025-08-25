import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import re

# --- KONFIGURASI HALAMAN & TEMA ---
st.set_page_config(
    page_title="Dashboard Penjualan Telkomsel",
    page_icon="📊",
    layout="wide"
)

# --- TEMA WARNA TELKOMSEL ---
TELKOMSEL_RED = "#E2001A"
TELKOMSEL_GREY = "#4A4A4A"
COLOR_SEQUENCE = [TELKOMSEL_RED, "#F58220", "#2E3192", "#FFC72C", "#00A79D", "#662D91", "#EC008C"]
KECAMATAN_COLORS = {"Kec. Tamalate": "#F58220", "Kec. Tamalanrea": "#2E3192"} # Warna spesifik untuk kecamatan

# --- CSS Kustom untuk Tampilan Modern ---
st.markdown(f"""
<style>
    .stApp {{
        background-color: #F0F2F6;
    }}
    .main-title {{
        color: {TELKOMSEL_RED};
        text-align: center;
        padding-bottom: 20px;
    }}
    div[data-testid="metric-container"] {{
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        border-left: 7px solid {TELKOMSEL_RED};
    }}
</style>
""", unsafe_allow_html=True)


# --- BAGIAN 1: FUNGSI-FUNGSI PENGOLAHAN DATA (DENGAN CACHING) ---
def kategori_paket(nama):
    nama = str(nama).lower()
    if nama.startswith("combo sakti"): return "Combo Sakti"
    elif "internet sakti" in nama: return "Internet Sakti"
    elif "super kaget" in nama: return "Super Kaget"
    elif "akrab" in nama: return "Paket Akrab"
    elif "omg" in nama: return "OMG"
    elif "games" in nama or "gamesmax" in nama: return "GamesMAX"
    elif "malam" in nama: return "Internet Malam"
    elif "unlimited" in nama: return "UnlimitedMAX"
    elif "maxstream" in nama: return "MaxStream"
    elif "telkomsel one" in nama or "indihome" in nama or "orbit" in nama: return "Internet Rumah"
    elif "seru" in nama: return "Super Seru"
    elif "voucher" in nama or "voucer" in nama: return "Voucher"
    elif "nelpon" in nama or "voice" in nama or "telepon" in nama: return "Nelpon"
    elif "bulk" in nama: return "BULK"
    elif "hot promo" in nama: return "Hot Promo"
    else: return "Lainnya"

def kategori_durasi(nama):
    nama = str(nama).lower()
    if re.search(r'\b30\s*(hari|hr)\b', nama) or 'bulanan' in nama: return "30 Hari"
    elif re.search(r'\b7\s*(hari|hr)\b', nama) or 'mingguan' in nama: return "7 Hari"
    elif re.search(r'\b1\s*(hari|hr)\b', nama) or 'harian' in nama: return "1 Hari"
    else: return "Durasi Lainnya"

@st.cache_data
def load_and_process_data():
    daftar_file = ["Hasil_Gabungan Kec. Tamalate.xlsx", "Hasil_Gabungan Kec.Tamalanrea.xlsx"]
    list_df = []
    for file in daftar_file:
        if not os.path.exists(file): continue
        df_temp = pd.read_excel(file)
        nama_kecamatan = os.path.basename(file).replace('Hasil_Gabungan ', '').replace('.xlsx', '').replace('Kec.', 'Kec. ')
        df_temp['Kecamatan'] = nama_kecamatan
        list_df.append(df_temp)

    if not list_df:
        st.error("File Excel tidak ditemukan. Pastikan file berada di folder yang sama.")
        return pd.DataFrame()

    df_gabungan = pd.concat(list_df, ignore_index=True)
    df_clean = df_gabungan[df_gabungan['Status'].str.upper() == 'SUCCESS'].copy()
    df_clean['Nama Paket'] = df_clean['Nama Paket'].fillna('[Nama Paket Tidak Diketahui]')
    df_clean['Jenis Paket'] = df_clean['Nama Paket'].apply(kategori_paket)
    df_clean['Durasi Paket'] = df_clean['Nama Paket'].apply(kategori_durasi)
    df_clean['Harga'] = pd.to_numeric(df_clean['Harga'], errors='coerce').fillna(0)
    return df_clean

# --- PANGGIL FUNGSI UNTUK MEMUAT DATA ---
df_clean = load_and_process_data()

# --- BAGIAN 2: TATA LETAK DASBOR ---

if not df_clean.empty:
    st.markdown('<h1 class="main-title">📊 Dashboard Analisis Penjualan Telkomsel</h1>', unsafe_allow_html=True)
    st.markdown("---")

    # --- FILTER ---
    st.sidebar.header("⚙️ Filter Data")
    kecamatan_options = ['Semua Kecamatan'] + list(df_clean['Kecamatan'].unique())
    selected_kecamatan = st.sidebar.selectbox("Pilih Kecamatan:", kecamatan_options)

    if selected_kecamatan == 'Semua Kecamatan':
        df_filtered = df_clean
    else:
        df_filtered = df_clean[df_clean['Kecamatan'] == selected_kecamatan]

    # --- ROW 1: KARTU KPI ---
    st.subheader("Ringkasan Kinerja")
    col1, col2, col3, col4 = st.columns(4)
    total_penjualan = df_filtered['Harga'].sum()
    jumlah_transaksi = len(df_filtered)
    rata_rata_transaksi = df_filtered['Harga'].mean() if jumlah_transaksi > 0 else 0
    paket_terlaris = df_filtered['Jenis Paket'].mode()[0] if not df_filtered.empty else "N/A"
    with col1:
        st.metric(label="Total Penjualan", value=f"Rp {total_penjualan:,.0f}")
    with col2:
        st.metric(label="Jumlah Transaksi", value=f"{jumlah_transaksi:,}")
    with col3:
        st.metric(label="Paket Terlaris", value=paket_terlaris)
    with col4:
        st.metric(label="Rata-rata Penjualan", value=f"Rp {rata_rata_transaksi:,.0f}")

    st.markdown("---")

    # --- ROW 2: VISUALISASI UTAMA ---
    col1, col2 = st.columns([2, 3])
    with col1:
        st.subheader("Analisis Hierarki Paket")
        path_hierarchy = ['Jenis Paket', 'Durasi Paket', 'Nama Paket']
        df_sunburst = df_filtered.dropna(subset=path_hierarchy).copy()
        fig_sunburst = px.sunburst(df_sunburst, path=path_hierarchy, values='Harga', color='Jenis Paket', color_discrete_sequence=COLOR_SEQUENCE, maxdepth=2)
        fig_sunburst.update_traces(textinfo='label+percent parent', hovertemplate='<b>%{label}</b><br>Total Penjualan: Rp %{value:,.0f}<br>Persentase: %{percentParent:.2%}')
        fig_sunburst.update_layout(margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig_sunburst, use_container_width=True)
    with col2:
        st.subheader("Top 10 Paket Terlaris (berdasarkan Transaksi)")
        top_paket = df_filtered['Nama Paket'].value_counts().nlargest(10).reset_index()
        top_paket.columns = ['Nama Paket', 'Jumlah Transaksi']
        fig_bar = px.bar(top_paket.sort_values('Jumlah Transaksi', ascending=True), x="Jumlah Transaksi", y="Nama Paket", orientation='h', text='Jumlah Transaksi', color_discrete_sequence=[TELKOMSEL_RED])
        fig_bar.update_layout(xaxis_title="Jumlah Transaksi", yaxis_title="", showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")

    # --- TAMPILAN KHUSUS UNTUK "SEMUA KECAMATAN" ---
    if selected_kecamatan == 'Semua Kecamatan':
        st.subheader("Perbandingan Kinerja per Jenis Paket Antar Kecamatan")
        df_agregat = df_clean.groupby(['Kecamatan', 'Jenis Paket']).size().reset_index(name='Jumlah')
        fig_comp = px.bar(df_agregat, x='Jenis Paket', y='Jumlah', color='Kecamatan', barmode='group', text_auto=True, color_discrete_map=KECAMATAN_COLORS)
        fig_comp.update_layout(xaxis_title="Jenis Paket", yaxis_title="Jumlah Transaksi", legend_title_text='Kecamatan')
        st.plotly_chart(fig_comp, use_container_width=True)
        
        # --- [VISUALISASI BARU] TREEMAP INTERAKTIF UNTUK PERBANDINGAN ---
        st.subheader("Drill-down Perbandingan Penjualan Antar Kecamatan")
        st.info("Klik pada kotak untuk melihat detail dari Kecamatan > Jenis Paket > Durasi Paket > Nama Paket.")
        
        # Hapus baris dengan nilai kosong di kolom path agar treemap tidak error
        path_treemap = ['Kecamatan', 'Jenis Paket', 'Durasi Paket', 'Nama Paket']
        df_treemap = df_clean.dropna(subset=path_treemap).copy()

        fig_treemap = px.treemap(
            df_treemap,
            path=path_treemap,
            values='Harga',
            color='Kecamatan',
            color_discrete_map=KECAMATAN_COLORS,
            hover_data={'Harga': ':,.0f'} # Format hover dengan pemisah ribuan
        )
        fig_treemap.update_layout(
            margin=dict(t=10, b=10, l=10, r=10)
        )
        fig_treemap.update_traces(
            textinfo="label+percent root",
            hovertemplate='<b>%{label}</b><br>Total Penjualan: Rp %{value:,.0f}'
        )
        st.plotly_chart(fig_treemap, use_container_width=True)
        # --- AKHIR DARI VISUALISASI BARU ---

    # --- Tampilkan Data Mentah di Expander ---
    with st.expander("Lihat Data Mentah Terfilter"):
        st.dataframe(df_filtered)

else:
    st.warning("Tidak dapat memuat data. Silakan periksa file Excel Anda.")