"""
Smoke tests for Global Life Expectancy Analytics Dashboard (2000-2025).
Run with: python tests/test_smoke.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split

from src.analytics.anomaly import compute_anomaly_flags
from src.analytics.metrics import compute_correlation_matrix
from src.data.loader import load_cleaned_data, load_prepared_for_ml


def test_data_loaders():
    df_clean = load_cleaned_data()
    assert df_clean.shape[0] == 5018, f"Expected 5018 rows, got {df_clean.shape[0]}"
    assert df_clean["Year"].min() == 2000
    assert df_clean["Year"].max() == 2025
    assert df_clean.isna().sum().sum() == 0, "Expected 0 nulls in cleaned data"

    df_ml = load_prepared_for_ml()
    assert df_ml.shape == (5018, 12), f"Expected (5018, 12), got {df_ml.shape}"
    assert df_ml.isna().sum().sum() == 0, "Expected 0 nulls in ML data"


def test_analytics_modules():
    df_clean = load_cleaned_data()
    corr = compute_correlation_matrix(df_clean)
    assert "Life_expectancy" in corr.columns
    assert not corr.empty

    df_anom = compute_anomaly_flags(df_clean)
    assert "has_any_anomaly" in df_anom.columns


def test_random_forest_what_if():
    df_ml = load_prepared_for_ml()
    features = [
        "Year",
        "Income composition of resources",
        "HIV/AIDS",
        "gdp_per_capita_usd",
        "health_spend_per_capita_usd",
        "infant_mortality_per_1000",
        "dtp3_coverage_pct",
        "sanitation_pct",
    ]
    model_df = df_ml.dropna(subset=["Life expectancy"]).copy()
    X_train, X_test, y_train, y_test = train_test_split(
        model_df[features], model_df["Life expectancy"], test_size=0.2, random_state=42
    )
    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    r2 = r2_score(y_test, model.predict(X_test))
    assert r2 > 0.90, f"Expected R2 > 0.90, got {r2:.4f}"


if __name__ == "__main__":
    test_data_loaders()
    test_analytics_modules()
    test_random_forest_what_if()
    print("ALL SMOKE TESTS PASSED!")
