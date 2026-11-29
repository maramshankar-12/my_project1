"""
Urban Flood Nowcasting Assistant — Interactive Dashboard
=========================================================
Streamlit dashboard for real-time flood risk prediction,
interactive scenario simulation, geospatial risk mapping,
and comparative AI model analytics.
"""

import streamlit as st
import pandas as pd
import numpy as np
import os
import joblib
import json
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(
    page_title="Urban Flood Nowcasting Assistant",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #475569;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border-radius: 10px;
        padding: 15px;
        border-left: 5px solid #2563EB;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_resources():
    models = {}
    models_dir = "results/models"
    if os.path.exists(models_dir):
        for f in os.listdir(models_dir):
            if f.endswith(".joblib"):
                name = f.replace(".joblib", "").replace("_", " ").title()
                models[name] = joblib.load(os.path.join(models_dir, f))
    
    scaler = None
    feature_cols = None
    if os.path.exists("data/processed/scaler.joblib"):
        scaler = joblib.load("data/processed/scaler.joblib")
    if os.path.exists("data/processed/feature_cols.joblib"):
        feature_cols = joblib.load("data/processed/feature_cols.joblib")
        
    terrain_df = None
    if os.path.exists("data/raw/terrain_grid.csv"):
        terrain_df = pd.read_csv("data/raw/terrain_grid.csv")

    eval_results = {}
    if os.path.exists("results/evaluation_results.json"):
        with open("results/evaluation_results.json", "r") as f:
            eval_results = json.load(f)

    comparison_df = None
    if os.path.exists("results/model_comparison.csv"):
        comparison_df = pd.read_csv("results/model_comparison.csv")

    return models, scaler, feature_cols, terrain_df, eval_results, comparison_df

models, scaler, feature_cols, terrain_df, eval_results, comparison_df = load_resources()

# Sidebar
st.sidebar.image("https://img.icons8.com/fluency/96/flood.png", width=70)
st.sidebar.title("Flood Nowcaster")
st.sidebar.markdown("**CSE276 — AI Foundations Project (P06)**\n*SIH26085: Drainage & Rainfall Coupling*")

menu = st.sidebar.radio(
    "Navigation",
    ["Overview & Live Prediction", "Spatial Grid Nowcast", "Model Performance & Benchmarks", "Feature Explanations"]
)

# ----------------- Tab 1: Live Prediction -----------------
if menu == "Overview & Live Prediction":
    st.markdown('<div class="main-header">🌊 Urban Flood Nowcasting Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Short-horizon flood risk estimation coupling rainfall intensity, drainage capacity, and micro-topography.</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("⚡ Rainfall & Environmental Parameters")
        rainfall_intensity = st.slider("Rainfall Intensity (mm/hr)", min_value=0.0, max_value=120.0, value=35.0, step=1.0)
        rainfall_duration = st.slider("Storm Duration (hours)", min_value=0.5, max_value=12.0, value=2.0, step=0.5)
        cumulative_24h = st.slider("Cumulative 24h Rainfall (mm)", min_value=0.0, max_value=250.0, value=25.0, step=5.0)
        antecedent_moisture = st.slider("Antecedent Soil Moisture (0 = dry, 1 = saturated)", min_value=0.0, max_value=1.0, value=0.50, step=0.05)
        season = st.selectbox("Season", ["monsoon", "pre_monsoon", "post_monsoon", "dry"])
        hour_of_day = st.slider("Hour of Day (0 - 23)", min_value=0, max_value=23, value=15)

    with col2:
        st.subheader("🏞️ Terrain & Infrastructure Conditions")
        elevation = st.slider("Elevation (m)", min_value=850.0, max_value=980.0, value=910.0, step=1.0)
        slope = st.slider("Slope (degrees)", min_value=0.0, max_value=30.0, value=3.0, step=0.5)
        imperviousness = st.slider("Impervious Surface Ratio (%)", min_value=5.0, max_value=100.0, value=65.0, step=1.0)
        drainage_capacity = st.slider("Drainage Outfall Capacity (mm/hr)", min_value=5.0, max_value=70.0, value=25.0, step=1.0)
        distance_to_water = st.slider("Distance to Main Drain / River (m)", min_value=0.0, max_value=3000.0, value=300.0, step=20.0)
        soil_type = st.selectbox("Soil Type", ["loamy", "clay", "sandy", "rocky"])

    st.markdown("---")

    selected_model_name = st.selectbox("Choose AI Model for Primary Inference", list(models.keys()) if models else ["No Models Found"])

    if st.button("🚀 Run Nowcast Prediction", use_container_width=True):
        if not models or scaler is None or feature_cols is None:
            st.error("Models or preprocessors not found. Please run main.py first to train models.")
        else:
            # Feature engineering for the single record
            slope_rad = np.radians(max(0.1, slope))
            elev_norm = (elevation - 850.0 + 1) / (980.0 - 850.0 + 1)
            twi = np.log(1 / (elev_norm * np.tan(slope_rad) + 0.01))
            runoff_surplus = max(0.0, rainfall_intensity - drainage_capacity)
            rainfall_vol = rainfall_intensity * rainfall_duration
            water_prox = 1 / (1 + distance_to_water / 500.0)
            imperv_rain = (imperviousness / 100.0) * rainfall_intensity
            h_sin = np.sin(2 * np.pi * hour_of_day / 24.0)
            h_cos = np.cos(2 * np.pi * hour_of_day / 24.0)

            sample_dict = {
                'elevation_m': elevation,
                'slope_deg': slope,
                'imperviousness_pct': imperviousness,
                'drainage_capacity_mmhr': drainage_capacity,
                'distance_to_waterbody_m': distance_to_water,
                'rainfall_intensity_mmhr': rainfall_intensity,
                'rainfall_duration_hr': rainfall_duration,
                'cumulative_rainfall_24h_mm': cumulative_24h,
                'antecedent_moisture': antecedent_moisture,
                'hour_of_day': hour_of_day,
                'runoff_surplus': runoff_surplus,
                'terrain_wetness_index': twi,
                'rainfall_volume': rainfall_vol,
                'water_proximity_score': water_prox,
                'imperv_rainfall_interaction': imperv_rain,
                'hour_sin': h_sin,
                'hour_cos': h_cos,
            }

            # One-hot encoded soil types
            for st_name in ['clay', 'loamy', 'rocky', 'sandy']:
                sample_dict[f'soil_type_{st_name}'] = 1.0 if soil_type == st_name else 0.0

            # One-hot encoded seasons
            for s_name in ['dry', 'monsoon', 'post_monsoon', 'pre_monsoon']:
                sample_dict[f'season_{s_name}'] = 1.0 if season == s_name else 0.0

            df_input = pd.DataFrame([sample_dict])
            # Align with trained columns
            for col in feature_cols:
                if col not in df_input.columns:
                    df_input[col] = 0.0
            df_input = df_input[feature_cols]

            scaled_input = scaler.transform(df_input)
            model = models[selected_model_name]
            pred = model.predict(scaled_input)[0]
            prob = None
            if hasattr(model, "predict_proba"):
                prob = model.predict_proba(scaled_input)[0]
                p_flood = float(prob[1])
            else:
                p_flood = float(pred)

            p_flood_pct = p_flood * 100.0

            # Dynamic continuous hazard tier
            if p_flood_pct < 25.0:
                risk_tier = "🟢 SAFE / MINIMAL RISK"
                tier_msg = "Normal Absorption: Infiltration and local drainage conduits are operating within safe hydraulic thresholds."
                alert_type = st.success
            elif p_flood_pct < 50.0:
                risk_tier = "🟡 MODERATE ADVISORY"
                tier_msg = "Localized Ponding Possible: Catchment saturation is moderate. Secondary drains may experience reduced flow velocity."
                alert_type = st.warning
            elif p_flood_pct < 75.0:
                risk_tier = "🟠 HIGH INUNDATION ALERT"
                tier_msg = "Substantial Waterlogging Imminent: Local drainage capacity is near peak capacity. Micro-depressions will begin ponding."
                alert_type = st.warning
            else:
                risk_tier = "🔴 CRITICAL FLASH FLOOD WARNING"
                tier_msg = "Drainage Overwhelmed: Severe flash flood threat. Active surface runoff exceedance in progress."
                alert_type = st.error

            r_col1, r_col2, r_col3 = st.columns(3)
            with r_col1:
                st.metric("Flood Risk Level", risk_tier)
            with r_col2:
                st.metric("Inundation Probability", f"{p_flood_pct:.1f}%")
            with r_col3:
                st.metric("Runoff Exceedance", f"{runoff_surplus:.1f} mm/hr")

            st.write(f"**Continuous Risk Spectrum ({p_flood_pct:.1f}%):**")
            st.progress(min(max(p_flood, 0.0), 1.0))

            alert_type(f"**Status Notice**: {tier_msg}")

            # Cross-model probability comparison
            with st.expander("🔍 View Probability Estimates Across All Models"):
                model_probs = []
                for m_name, m_obj in models.items():
                    try:
                        if hasattr(m_obj, "predict_proba"):
                            m_p = m_obj.predict_proba(scaled_input)[0][1] * 100.0
                        else:
                            m_p = float(m_obj.predict(scaled_input)[0]) * 100.0
                        model_probs.append({"AI Model": m_name, "Inundation Probability": f"{m_p:.1f}%"})
                    except Exception:
                        pass
                if model_probs:
                    st.dataframe(pd.DataFrame(model_probs), use_container_width=True)

# ----------------- Tab 2: Spatial Grid -----------------
elif menu == "Spatial Grid Nowcast":
    st.markdown('<div class="main-header">🗺️ City-Scale Spatial Flood Heatmap</div>', unsafe_allow_html=True)
    st.markdown("Visualizing synthetic DEM terrain, simulated catchment elevation, and flood risk zones.")

    if os.path.exists("results/figures/flood_heatmap.png"):
        st.image("results/figures/flood_heatmap.png", caption="Grid Elevation vs Simulated Flood Risk", use_container_width=True)
    else:
        st.info("Heatmap image not found. Run `python main.py` to generate spatial assets.")

    if os.path.exists("results/figures/rainfall_vs_flood.png"):
        st.image("results/figures/rainfall_vs_flood.png", caption="Rainfall Intensity vs Flood Occurrence & Seasonal Variation", use_container_width=True)

# ----------------- Tab 3: Model Performance -----------------
elif menu == "Model Performance & Benchmarks":
    st.markdown('<div class="main-header">📊 Model Benchmark & Comparative Analytics</div>', unsafe_allow_html=True)
    st.markdown("Rigorous evaluation across 5 Machine Learning architectures under test splits.")

    if comparison_df is not None:
        st.subheader("Leaderboard")
        st.dataframe(comparison_df.style.highlight_max(axis=0, color="#dcfce7"), use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        if os.path.exists("results/figures/model_comparison.png"):
            st.image("results/figures/model_comparison.png", caption="Accuracy & F1 Comparisons", use_container_width=True)
    with col2:
        if os.path.exists("results/figures/roc_curves.png"):
            st.image("results/figures/roc_curves.png", caption="Receiver Operating Characteristic (ROC)", use_container_width=True)

    if os.path.exists("results/figures/confusion_matrices.png"):
        st.image("results/figures/confusion_matrices.png", caption="Confusion Matrices across Tested Algorithms", use_container_width=True)

# ----------------- Tab 4: Feature Explanations -----------------
elif menu == "Feature Explanations":
    st.markdown('<div class="main-header">🔍 AI Interpretability & Feature Importance</div>', unsafe_allow_html=True)
    st.markdown("Identifying dominant hydrologic and geographic drivers of urban flash floods.")

    if os.path.exists("results/figures/feature_importance.png"):
        st.image("results/figures/feature_importance.png", caption="Top Predictive Features (Gini Importance)", use_container_width=True)

    if os.path.exists("results/figures/feature_correlations.png"):
        st.image("results/figures/feature_correlations.png", caption="Feature Correlation Matrix", use_container_width=True)
