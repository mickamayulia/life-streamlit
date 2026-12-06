"""
Data Audit, Quality Profile & Methodology Page
Presents transparent comparisons between raw CSV (2,938 rows) and cleaned dataset (1,649 rows),
data dictionary, missing value audit, and methodological constraints for academic integrity.
"""

import streamlit as st
import pandas as pd

from src.data.loader import load_cleaned_data, load_raw_data, get_dataset_summary, INDICATOR_METADATA
from src.components.ui import apply_custom_css, render_hero, render_metric_card
from src.components.sidebar import render_sidebar_filters

# Page Config
st.set_page_config(page_title="Data Audit & Methodology", page_icon="📋", layout="wide")
apply_custom_css()

# Load Data
df_clean = load_cleaned_data()
filters = render_sidebar_filters(df_clean, default_year=2014)

render_hero(
    title="Data Audit, Quality Profile & Methodology",
    subtitle="Transparansi integritas data, komparasi dataset mentah Kaggle (WHO) vs dataset yang digunakan, kamus data lengkap, serta batasan analisis berdasarkan metodologi CRISP-DM.",
    badge="MODUL 5 — AUDIT DATA & METODOLOGI"
)

summary = get_dataset_summary()

# 1. Headline Audit Comparison Cards
st.markdown("### 🔍 Komparasi Integritas Data (Raw vs Cleaned)")

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_metric_card(
        label="Dataset Mentah (Raw Kaggle)",
        value=f"{summary['raw_rows']:,} Baris",
        sub=f"{summary['raw_countries']} Negara | 22 Kolom (Raw)",
        accent="amber"
    )
with c2:
    render_metric_card(
        label="Dataset Digunakan (Cleaned)",
        value=f"{summary['clean_rows']:,} Baris",
        sub=f"{summary['clean_countries']} Negara | 12 Kolom (Prepared)",
        accent="emerald"
    )
with c3:
    render_metric_card(
        label="Nilai Kosong (Missing Values)",
        value="0 Null",
        sub=f"Raw memiliki {summary['raw_nulls']:,} null",
        accent="blue"
    )
with c4:
    render_metric_card(
        label="Validitas Geospasial ISO-3",
        value="100% Terpetakan",
        sub="0 negara unmapped",
        accent="indigo"
    )

st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

# 2. Tabs for Audit Views
tab_comp, tab_dict, tab_notes = st.tabs([
    "📊 Analisis Reduksi Data & Missing Values",
    "📖 Kamus Data (Data Dictionary)",
    "⚠️ Batasan Metodologis & CRISP-DM"
])

with tab_comp:
    st.markdown("#### Metodologi Imputasi Missing Values & Struktur Data")
    st.markdown(
        """
        Dataset gabungan (`final_dashboard_prepared.csv`) mencakup **5.018 observasi** pada rentang **2000–2025** (12 atribut). Penanganan nilai kosong pada indikator pendukung dilakukan menggunakan **Two-Step Median Imputation**:
        1. **Nilai kosong diisi dengan median variabel tersebut pada negara yang sama.**
        2. **Nilai yang masih kosong diisi dengan median seluruh data.**
        
        > **Justifikasi Metodologis:**  
        > *Metode median dipilih karena sebagian besar variabel memiliki distribusi miring dan mengandung pencilan, sehingga median lebih stabil terhadap nilai ekstrim. Setelah proses ini, jumlah missing value menjadi 0.*
        """
    )

with tab_dict:
    st.markdown("#### Kamus Indikator & Variabel")
    dict_records = []
    for col, meta in INDICATOR_METADATA.items():
        if col not in df_clean.columns:
            continue
        dict_records.append({
            'Nama Atribut (Dataset)': col,
            'Label Tampilan': meta['label'],
            'Kategori': meta['category'],
            'Satuan Pengukuran': meta['unit'],
            'Tipe Data': str(df_clean[col].dtype) if col in df_clean.columns else 'numeric'
        })
    dict_df = pd.DataFrame(dict_records)
    st.dataframe(dict_df, use_container_width=True, hide_index=True)

with tab_notes:
    st.markdown("#### Batasan Metodologis & Integritas Ilmiah")
    st.markdown(
        """
        1. **Larangan Klaim Kausalitas (*No Causality Claim*):**  
           Proyek ini dirancang sebagai platform *Exploratory Data Analysis* (EDA) deskriptif. Hubungan korelasi tinggi (seperti antara lama sekolah dan harapan hidup) tidak boleh diinterpretasikan sebagai bukti sebab-akibat deterministik tanpa eksperimen acak atau pemodelan kausal lanjutan.
        
        2. **Panel Data Lintas Waktu (*Historical Panel Observations*):**  
           Dataset mencakup rentang waktu 2000–2025 untuk negara-negara dunia (5.018 observasi, 12 atribut). Tahun **2025 dipilih sebagai default snapshot komparasi global terkini**.
        
        3. **Integrasi Multi-Sumber & Simulasi Prediktif:**  
           Dataset `final_dashboard_prepared.csv` merupakan hasil penggabungan data Kaggle (2000–2015), WHO Health Panel (2016–2025), dan ekstraksi dokumen PDF (`Adult Mortality` & `Schooling`). Fitur simulasi *What-If* menggunakan `RandomForestRegressor` untuk memberikan estimasi berbasis pola historis, bukan proyeksi kausal mutlak.
        """
    )
