"""
Page 6: Simulasi What-If (Random Forest Regressor)
"""

import streamlit as st
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

from src.data.loader import load_prepared_for_ml, load_cleaned_data
from src.components.ui import apply_custom_css, render_hero
from src.components.sidebar import render_sidebar_filters

st.set_page_config(
    page_title="What-If Simulation | Global Life Expectancy",
    page_icon="🤖",
    layout="wide",
)

apply_custom_css()

render_hero(
    title="Simulasi & Prediksi What-If (Random Forest)",
    subtitle="Uji skenario perubahan indikator kesehatan, ekonomi, dan sosial secara real-time terhadap estimasi angka harapan hidup.",
    badge="MACHINE LEARNING SIMULATION"
)

df = load_prepared_for_ml()
render_sidebar_filters(load_cleaned_data(), default_year=2025)

FEATURES = [
    'Year',
    'Income composition of resources',
    'HIV/AIDS',
    'gdp_per_capita_usd',
    'health_spend_per_capita_usd',
    'infant_mortality_per_1000',
    'dtp3_coverage_pct',
    'sanitation_pct',
]
TARGET = 'Life expectancy'


@st.cache_resource(show_spinner="Melatih model Random Forest...")
def train_rf_model(data: pd.DataFrame):
    model_df = data.dropna(subset=[TARGET]).copy()
    X = model_df[FEATURES]
    y = model_df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    r2 = r2_score(y_test, preds)
    mae = mean_absolute_error(y_test, preds)
    return model, r2, mae


model, r2, mae = train_rf_model(df)

m1, m2, m3 = st.columns(3)
m1.metric("Model", "Random Forest")
m2.metric("Akurasi Uji (R²)", f"{r2 * 100:.1f}%")
m3.metric("Mean Absolute Error (MAE)", f"{mae:.2f} tahun")

st.markdown("---")

# Baseline selector
col_sel1, col_sel2 = st.columns(2)
with col_sel1:
    countries = sorted(df['Country'].unique())
    default_idx = countries.index("Indonesia") if "Indonesia" in countries else 0
    selected_country = st.selectbox("Pilih Negara Baseline", countries, index=default_idx)
with col_sel2:
    years = sorted(df[df['Country'] == selected_country]['Year'].unique(), reverse=True)
    selected_year = st.selectbox("Pilih Tahun Baseline", years, index=0)

baseline_row = df[(df['Country'] == selected_country) & (df['Year'] == selected_year)].iloc[0]
baseline_actual = float(baseline_row[TARGET])

st.markdown("### 🎛️ Atur Parameter Simulasi *What-If*")
c1, c2, c3 = st.columns(3)

inputs = {}
with c1:
    inputs['gdp_per_capita_usd'] = st.slider(
        "GDP per Capita (USD)",
        min_value=float(df['gdp_per_capita_usd'].min()),
        max_value=float(df['gdp_per_capita_usd'].quantile(0.95)),
        value=float(min(baseline_row['gdp_per_capita_usd'], df['gdp_per_capita_usd'].quantile(0.95))),
    )
    inputs['health_spend_per_capita_usd'] = st.slider(
        "Health Spend per Capita (USD)",
        min_value=float(df['health_spend_per_capita_usd'].min()),
        max_value=float(df['health_spend_per_capita_usd'].quantile(0.95)),
        value=float(min(baseline_row['health_spend_per_capita_usd'], df['health_spend_per_capita_usd'].quantile(0.95))),
    )
    inputs['Income composition of resources'] = st.slider(
        "Income Composition of Resources (0–1)",
        min_value=0.0,
        max_value=1.0,
        value=float(baseline_row['Income composition of resources']),
        step=0.01,
    )

with c2:
    inputs['Year'] = st.slider(
        "Tahun Simulasi",
        min_value=int(df['Year'].min()),
        max_value=int(df['Year'].max()),
        value=int(selected_year),
        step=1,
    )
    inputs['sanitation_pct'] = st.slider(
        "Akses Sanitasi (%)",
        min_value=0.0,
        max_value=100.0,
        value=float(baseline_row['sanitation_pct']),
        step=0.5,
    )
    inputs['dtp3_coverage_pct'] = st.slider(
        "Cakupan Imunisasi DTP3 (%)",
        min_value=0.0,
        max_value=100.0,
        value=float(baseline_row['dtp3_coverage_pct']),
        step=1.0,
    )

with c3:
    inputs['infant_mortality_per_1000'] = st.slider(
        "Infant Mortality (per 1.000)",
        min_value=0.0,
        max_value=float(df['infant_mortality_per_1000'].max()),
        value=float(baseline_row['infant_mortality_per_1000']),
        step=0.5,
    )
    inputs['HIV/AIDS'] = st.slider(
        "HIV/AIDS (per 1.000)",
        min_value=0.0,
        max_value=float(df['HIV/AIDS'].quantile(0.98)),
        value=float(min(baseline_row['HIV/AIDS'], df['HIV/AIDS'].quantile(0.98))),
        step=0.1,
    )

input_df = pd.DataFrame([[inputs[f] for f in FEATURES]], columns=FEATURES)
predicted_le = float(model.predict(input_df)[0])
delta = predicted_le - baseline_actual

st.markdown("---")
res1, res2 = st.columns(2)
res1.metric(
    f"Baseline Aktual ({selected_country}, {selected_year})",
    f"{baseline_actual:.2f} tahun",
)
res2.metric(
    "Hasil Prediksi Simulasi What-If",
    f"{predicted_le:.2f} tahun",
    delta=f"{delta:+.2f} tahun dari baseline",
)
