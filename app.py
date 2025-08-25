# app.py

import streamlit as st
import pandas as pd
import os
import re
import plotly.express as px

# --- Konfigurasi Halaman Web ---
st.set_page_config(
    page_title="Dasbor Analisis Penjualan",
    page_icon="📊",
    layout="wide"
)

# --- BAGIAN 1: FUNGSI-FUNGSI UTAMA (CACHE UNTUK PERFORMA) ---
# Menambahkan @st.cache_data membuat fungsi hanya dijalankan sekali jika input sama
@st.cache_data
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

@st.cache_data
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

# --- BAGIAN 2: MEMUAT DAN MEMPROSES DATA (CACHE UNTUK PERFORMA) ---
@st.cache_data
def muat_data():
    daftar_file = ["Hasil_Gabungan Kec. Tamalate.xlsx", "Hasil_Gabungan Kec.Tamalanrea.xlsx"]
    list_df = []
    for file in daftar_file:
        if os.path.exists(file):
            df_temp = pd.read_excel(file)
            nama_kecamatan = os.path.basename(file).replace('Hasil_Gabungan ', '').replace('.xlsx', '')
            df_temp['Kecamatan'] = nama_kecamatan
            list_df.append(df_temp)
    
    if not list_df:
        return pd.DataFrame() # Kembalikan dataframe kosong jika tidak ada file

    df_gabungan = pd.concat(list_df, ignore_index=True)
    df_clean = df_gabungan[df_gabungan['Status'].str.upper() == 'SUCCESS'].copy()
    df_clean['Nama Paket'] = df_clean['Nama Paket'].fillna('[Nama Paket Tidak Diketahui]')
    df_clean["Jenis Paket"] = df_clean["Nama Paket"].apply(kategori_paket)
    df_clean["Durasi Paket"] = df_clean["Nama Paket"].apply(kategori_durasi)
    return df_clean

# --- BAGIAN 3: TAMPILAN UTAMA DASHBOARD ---
st.title("📊 Dasbor Analisis Penjualan Paket")

# Muat data
df_clean = muat_data()

if df_clean.empty:
    st.error("Gagal memuat data. Pastikan file Excel ada di folder yang sama.")
else:
    st.success(f"✅ Berhasil memuat dan memproses {len(df_clean)} transaksi dari {df_clean['Kecamatan'].nunique()} kecamatan.")

    # --- Pilihan Tampilan ---
    st.sidebar.header("Pilih Tampilan")
    tampilan = st.sidebar.radio(
        "Pilih jenis analisis:",
        ("Analisis Gabungan (Drill-Down)", "Perbandingan Antar Kecamatan")
    )

    if tampilan == "Analisis Gabungan (Drill-Down)":
        st.header("Analisis Gabungan (Drill-Down)")
        
        fig_gabungan = px.sunburst(
            df_clean,
            path=['Jenis Paket', 'Durasi Paket', 'Nama Paket'],
            title="<b>Struktur Penjualan Gabungan</b>",
            color='Jenis Paket'
        )
        fig_gabungan.update_traces(
            textinfo='label+percent parent',
            hovertemplate='<b>%{label}</b><br>Jumlah: %{value}<br>% dari induk: %{percentParent:.2%}'
        )
        st.plotly_chart(fig_gabungan, use_container_width=True)

    elif tampilan == "Perbandingan Antar Kecamatan":
        st.header("Perbandingan Langsung Antar Kecamatan")
        
        # Grafik Batang
        df_agregat = df_clean.groupby(['Kecamatan', 'Jenis Paket']).size().reset_index(name='Jumlah')
        fig_perbandingan = px.bar(
            df_agregat,
            x='Jenis Paket',
            y='Jumlah',
            color='Kecamatan',
            barmode='group',
            title='<b>Perbandingan Jumlah Transaksi per Jenis Paket</b>',
            text_auto=True
        )
        fig_perbandingan.update_layout(title_x=0.5, yaxis_title="Jumlah Transaksi")
        fig_perbandingan.update_xaxes(tickangle=45)
        
        st.plotly_chart(fig_perbandingan, use_container_width=True)
        
        # Menampilkan data mentah di bawah
        with st.expander("Lihat Data Gabungan"):
            st.dataframe(df_clean)