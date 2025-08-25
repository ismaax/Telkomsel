import streamlit as st
import pandas as pd
import plotly.express as px
import os
import re

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="Dashboard Penjualan Telkomsel",
    page_icon="✨",
    layout="wide"
)

# --- TEMA WARNA ---
TELKOMSEL_RED = "#E2001A"
COLOR_SEQUENCE = ["#E2001A", "#F58220", "#2E3192", "#FFC72C", "#00A79D"]
KECAMATAN_COLORS = {"Kec. Tamalate": "#F58220", "Kec. Tamalanrea": "#2E3192"}
PIE_COLORS = ["#E2001A", "#FF7F0E", "#1F77B4", "#2CA02C",
              "#9467BD", "#D62728", "#8C564B", "#17BECF", "#BCBD22"]

# --- CSS KUSTOM ---
### PERBAIKAN 1: Latar belakang gradasi hitam-merah dengan konten putih
st.markdown("""
<style>
/* Latar Belakang Utama (Gradasi Hitam-Merah) */
[data-testid="stAppViewContainer"] > .main {
    background: linear-gradient(180deg, #000000 0%, #5a000a 40%, #b00015 70%, #E2001A 100%);
    color: white; 
    padding: 2rem 1rem;
}

/* Sidebar Tetap Gelap */
[data-testid="stSidebar"] > div:first-child {
    background: linear-gradient(160deg, #61000b, #000000 85%);
    color: white;
}
[data-testid="stSidebar"] label {
    color: white !important;
}

/* Konten Utama (Card Putih di atas gradasi) */
.block-container {
    max-width: 90% !important;
    background: rgba(255,255,255,0.98);   /* Putih sedikit transparan */
    border-radius: 16px;
    padding: 2rem 2.5rem;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    color: #333333 !important;   /* teks default jadi hitam biar kontras */
}

/* Header Custom (di dalam card putih) */
.custom-header {
    text-align: center;
    padding: 1.5rem 0;
    background: linear-gradient(90deg, #E2001A, #ff4500);
    border-radius: 12px;
    color: white;
    margin-bottom: 2rem;
    box-shadow: 0 4px 15px rgba(226,0,26,0.4);
}

/* KPI Cards (Putih Bersih) */
[data-testid="stMetric"] {
    background: white !important;
    border: 1px solid #e6e6e6;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    text-align: center;
}
.stMetricLabel {
    color: #555 !important;
}
.stMetricValue {
    color: #E2001A !important;
    font-weight: 700;
}

/* Chart Container (Card Putih) */
.stPlotlyChart {
    background: white !important;
    border: 1px solid #e6e6e6;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}
</style>
""", unsafe_allow_html=True)

# --- Fungsi Data ---
@st.cache_data
def load_and_process_data():
    daftar_file = ["Hasil_Gabungan Kec. Tamalate.xlsx", "Hasil_Gabungan Kec.Tamalanrea.xlsx"]
    list_df = []
    for file in daftar_file:
        if not os.path.exists(file):
            continue
        df_temp = pd.read_excel(file)
        nama_kecamatan = os.path.basename(file).replace('Hasil_Gabungan ', '').replace('.xlsx', '').replace('Kec.', 'Kec. ')
        df_temp['Kecamatan'] = nama_kecamatan
        list_df.append(df_temp)
    if not list_df:
        st.error("❌ File Excel tidak ditemukan. Pastikan file ada di folder yang sama.")
        return pd.DataFrame()
    df_gabungan = pd.concat(list_df, ignore_index=True)
    df_clean = df_gabungan[df_gabungan['Status'].str.upper() == 'SUCCESS'].copy()
    df_clean['Nama Paket'] = df_clean['Nama Paket'].fillna('[Nama Paket Tidak Diketahui]')
    df_clean['Jenis Paket'] = df_clean['Nama Paket'].apply(kategori_paket)
    df_clean['Durasi Paket'] = df_clean['Nama Paket'].apply(kategori_durasi)
    df_clean['Harga'] = pd.to_numeric(df_clean['Harga'], errors='coerce').fillna(0)
    return df_clean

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
    elif re.search(r'\b28\s*(hari|hr)\b', nama): return "28 Hari"
    elif re.search(r'\b21\s*(hari|hr)\b', nama): return "21 Hari"
    elif re.search(r'\b14\s*(hari|hr)\b', nama): return "14 Hari"
    elif re.search(r'\b7\s*(hari|hr)\b', nama) or 'mingguan' in nama: return "7 Hari"
    elif re.search(r'\b5\s*(hari|hr)\b', nama): return "5 Hari"
    elif re.search(r'\b3\s*(hari|hr)\b', nama): return "3 Hari"
    elif re.search(r'\b1\s*(hari|hr)\b', nama) or 'harian' in nama: return "1 Hari"
    else: return "Durasi Lainnya"

# --- Load Data ---
df_clean = load_and_process_data()

if not df_clean.empty:
    # --- Header ---
    st.markdown('<div class="custom-header"><h1>📊 Dashboard Penjualan Telkomsel</h1></div>', unsafe_allow_html=True)

    # --- Sidebar ---
    st.sidebar.header("⚙️ Filter Data")
    kecamatan_options = ['Semua Kecamatan'] + list(df_clean['Kecamatan'].unique())
    selected_kecamatan = st.sidebar.selectbox("Pilih Kecamatan:", kecamatan_options)

    df_filtered = df_clean if selected_kecamatan == "Semua Kecamatan" else df_clean[df_clean['Kecamatan'] == selected_kecamatan]

    # --- KPI ---
    st.subheader("Ringkasan Kinerja")
    col1, col2, col3, col4 = st.columns(4)
    total_penjualan = df_filtered['Harga'].sum()
    jumlah_transaksi = len(df_filtered)
    rata_rata_transaksi = df_filtered['Harga'].mean() if jumlah_transaksi > 0 else 0
    paket_terlaris = df_filtered['Jenis Paket'].mode()[0] if not df_filtered.empty else "N/A"

    with col1: st.metric("Total Penjualan", f"Rp {total_penjualan:,.0f}")
    with col2: st.metric("Jumlah Transaksi", f"{jumlah_transaksi:,}")
    with col3: st.metric("Paket Terlaris", paket_terlaris)
    with col4: st.metric("Rata-rata Penjualan", f"Rp {rata_rata_transaksi:,.0f}")

    st.markdown("<br>", unsafe_allow_html=True)

    # --- Sunburst + Top Paket ---
    col1, col2 = st.columns([2, 3])
    with col1:
        st.subheader("Analisis Hierarki Paket")
        path_hierarchy = ['Jenis Paket', 'Durasi Paket', 'Nama Paket']
        df_sunburst = df_filtered.dropna(subset=path_hierarchy).copy()
        df_sunburst['Jumlah Transaksi'] = 1

        fig_sunburst = px.sunburst(
            df_sunburst, path=path_hierarchy, values='Harga', color='Jenis Paket',
            color_discrete_sequence=COLOR_SEQUENCE, maxdepth=2, custom_data=['Jumlah Transaksi']
        )
        fig_sunburst.update_traces(
            textinfo='label+percent parent',
            hovertemplate="<b>%{label}</b><br>Harga: Rp %{value:,.0f}<br>Jumlah Transaksi: %{customdata[0]:,}<extra></extra>",
            ### PERBAIKAN 2: Menambahkan garis pemisah putih di sunburst
            marker=dict(line=dict(color='#FFFFFF', width=1.5))
        )
        fig_sunburst.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", font_color="#333333",
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_sunburst, use_container_width=True)

    with col2:
        st.subheader("Top 10 Paket Terlaris")
        top_paket = df_filtered['Nama Paket'].value_counts().nlargest(10).reset_index()
        top_paket.columns = ['Nama Paket', 'Jumlah Transaksi']
        fig_bar = px.bar(top_paket.sort_values('Jumlah Transaksi', ascending=True),
                         x="Jumlah Transaksi", y="Nama Paket", orientation='h',
                         text='Jumlah Transaksi', color_discrete_sequence=[TELKOMSEL_RED])
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", font_color="#333333",
            ### PERBAIKAN 3: Menambah margin kanan agar teks tidak terpotong
            margin=dict(l=10, r=40, t=10, b=10), 
            xaxis_title="Jumlah Transaksi", yaxis_title=None,
            xaxis=dict(showgrid=True), 
            yaxis=dict(showgrid=False, automargin=True)
        )
        fig_bar.update_traces(textposition='outside', cliponaxis=False) # cliponaxis=False penting
        st.plotly_chart(fig_bar, use_container_width=True)

    # --- Jika Semua Kecamatan → tampilkan perbandingan + pie chart ---
    if selected_kecamatan == "Semua Kecamatan":
        st.subheader("Perbandingan Kinerja Antar Kecamatan")
        df_agregat = df_clean.groupby(['Kecamatan', 'Jenis Paket']).size().reset_index(name='Jumlah')
        fig_comp = px.bar(df_agregat, x='Jenis Paket', y='Jumlah', color='Kecamatan',
                          barmode='group', text_auto=True, color_discrete_map=KECAMATAN_COLORS)
        fig_comp.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", font_color="#333333",
            ### PERBAIKAN 3 (lanjutan): Margin juga disesuaikan untuk chart ini
            margin=dict(l=20, r=20, t=40, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_comp, use_container_width=True)

        st.subheader("📌 Distribusi Penjualan per Kecamatan")
        unique_kecamatans = df_clean['Kecamatan'].unique()
        if len(unique_kecamatans) > 0:
            cols = st.columns(len(unique_kecamatans))
            for idx, kec in enumerate(unique_kecamatans):
                with cols[idx]:
                    df_pie = df_clean[df_clean['Kecamatan'] == kec].copy()
                    
                    df_pie_grouped = df_pie.groupby('Jenis Paket').agg(
                        Harga=('Harga', 'sum'),
                        Jumlah_Transaksi=('Jenis Paket', 'count')
                    ).reset_index()

                    fig_pie = px.pie(
                        df_pie_grouped, names='Jenis Paket', values='Harga', title=f"<b>{kec}</b>",
                        color='Jenis Paket', color_discrete_sequence=PIE_COLORS,
                        custom_data=['Jumlah_Transaksi'], hole=0.4
                    )
                    fig_pie.update_traces(
                        ### PERBAIKAN 4: Tampilkan semua label, atur posisi, dan pastikan ada garis
                        textinfo='percent+label', 
                        textposition='inside', # Pindahkan label ke dalam agar lebih rapi
                        textfont_color="white", 
                        textfont_size=12,
                        hovertemplate="<b>%{label}</b><br>Harga: Rp %{value:,.0f}<br><b>Jumlah Transaksi: %{customdata[0]:,}</b><extra></extra>",
                        pull=[0.05 if n == df_pie_grouped['Harga'].idxmax() else 0 for n in df_pie_grouped.index],
                        marker=dict(line=dict(color='#FFFFFF', width=2))
                    )
                    fig_pie.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)", font_color="#333333",
                        title_font_color="#333333", title_x=0.5,
                        showlegend=False,
                        # Uniform an outside text orientation
                        uniformtext_minsize=8, uniformtext_mode='hide',
                        margin=dict(l=20, r=20, t=50, b=20)
                    )
                    st.plotly_chart(fig_pie, use_container_width=True)

        st.subheader("Drill-down Perbandingan Penjualan")
        path_treemap = ['Kecamatan', 'Jenis Paket', 'Durasi Paket', 'Nama Paket']
        df_treemap = df_clean.copy()
        df_treemap['Jumlah Transaksi'] = 1 
        
        fig_treemap = px.treemap(
            df_treemap,
            path=path_treemap,
            values='Jumlah Transaksi', 
            color='Kecamatan',
            color_discrete_map=KECAMATAN_COLORS,
            custom_data=['Harga']
        )
        
        fig_treemap.update_traces(
            texttemplate="<b>%{label}</b><br>%{value} Transaksi",
            hovertemplate="<b>%{label}</b><br>Jumlah Transaksi: %{value}<br>Total Harga: Rp %{customdata[0]:,.0f}<extra></extra>",
            textposition='middle center',
            textfont=dict(color='white', size=14),
            ### PERBAIKAN 5: Menampilkan garis pemisah hitam secara permanen
            marker_line_color='black',
            marker_line_width=1.5
        )
        fig_treemap.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=5, r=5, t=5, b=5)
        )
        st.plotly_chart(fig_treemap, use_container_width=True)

    # --- Data mentah ---
    with st.expander("Lihat Detail Data Terfilter"):
        st.dataframe(df_filtered)

else:
    st.warning("⚠️ Tidak ada data yang bisa ditampilkan.")