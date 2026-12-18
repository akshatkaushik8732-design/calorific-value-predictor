"""
Streamlit Application: Machine Learning-Based Prediction of Calorific Value
of Solid Fuels Using Proximate Analysis Data

A premium scientific dashboard for predicting calorific values from
proximate analysis parameters using machine learning models.

Institution: IET, Lucknow
Level: B.Tech Chemical Engineering Mini-Project
"""

import streamlit as st
import pandas as pd
import numpy as np
import json
import os
import sys

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from src.validation import (
    validate_proximate_composition,
    validate_dataset,
    MJ_TO_KCAL,
    VALID_RANGES,
)
from src.data_loader import load_dataset, generate_synthetic_dataset
from src.predict import predict_calorific_value, check_prediction_domain, load_trained_model
from src.visualizations import (
    plot_actual_vs_predicted,
    plot_residuals,
    plot_model_comparison,
    plot_feature_importance,
    plot_correlation_heatmap,
    plot_distribution,
    plot_fuel_category_distribution,
    plot_cv_boxplot_by_fuel,
)

# ─────────────────────────── Page Config ───────────────────────────

st.set_page_config(
    page_title="Calorific Value Predictor | IET Lucknow",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────── Custom CSS ────────────────────────────

st.markdown("""
<style>
    /* Import fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap');

    /* Global styling */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* Main header */
    .main-header {
        background: linear-gradient(135deg, #0a1628 0%, #132742 50%, #0d2137 100%);
        padding: 2rem 2.5rem;
        border-radius: 12px;
        border: 1px solid rgba(0, 212, 170, 0.15);
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.3);
    }
    .main-header h1 {
        color: #e8f4f8;
        font-size: 1.6rem;
        font-weight: 700;
        margin: 0 0 0.3rem 0;
        letter-spacing: -0.02em;
    }
    .main-header p {
        color: #7eb8c9;
        font-size: 0.85rem;
        margin: 0;
        font-weight: 400;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #0f1f35 0%, #162a45 100%);
        padding: 1.2rem 1.4rem;
        border-radius: 10px;
        border: 1px solid rgba(0, 212, 170, 0.12);
        text-align: center;
        transition: border-color 0.2s;
    }
    .metric-card:hover {
        border-color: rgba(0, 212, 170, 0.35);
    }
    .metric-value {
        color: #00d4aa;
        font-size: 1.8rem;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
        display: block;
        margin-bottom: 0.3rem;
    }
    .metric-label {
        color: #7eb8c9;
        font-size: 0.75rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }

    /* Info cards */
    .info-card {
        background: linear-gradient(135deg, #0f1f35 0%, #162a45 100%);
        padding: 1.5rem;
        border-radius: 10px;
        border: 1px solid rgba(0, 188, 212, 0.12);
        margin-bottom: 1rem;
    }
    .info-card h3 {
        color: #00bcd4;
        font-size: 1rem;
        font-weight: 600;
        margin: 0 0 0.8rem 0;
    }
    .info-card p {
        color: #b0c4d0;
        font-size: 0.85rem;
        line-height: 1.6;
    }

    /* Prediction result */
    .prediction-result {
        background: linear-gradient(135deg, #0a2a1a 0%, #0f3d2a 100%);
        padding: 2rem;
        border-radius: 12px;
        border: 1px solid rgba(0, 212, 170, 0.25);
        text-align: center;
        margin: 1rem 0;
    }
    .prediction-value {
        color: #00d4aa;
        font-size: 2.8rem;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
    }
    .prediction-unit {
        color: #7eb8c9;
        font-size: 1rem;
        font-weight: 400;
    }

    /* Warning box */
    .warning-box {
        background: rgba(255, 152, 0, 0.08);
        border: 1px solid rgba(255, 152, 0, 0.25);
        padding: 1rem;
        border-radius: 8px;
        color: #ffb74d;
        font-size: 0.85rem;
    }

    /* Section headers */
    .section-header {
        color: #e8f4f8;
        font-size: 1.15rem;
        font-weight: 600;
        margin: 1.5rem 0 0.8rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid rgba(0, 212, 170, 0.15);
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a1628 0%, #0d1f38 100%);
    }
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: #e8f4f8;
    }

    /* Table styling */
    .dataframe {
        font-size: 0.82rem;
    }

    /* Hide default Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────── Session State ─────────────────────────

if "model_bundle" not in st.session_state:
    st.session_state.model_bundle = None
    # Try to load model on startup
    try:
        st.session_state.model_bundle = load_trained_model(
            os.path.join(PROJECT_ROOT, "models")
        )
    except Exception:
        pass

if "dataset" not in st.session_state:
    st.session_state.dataset = None
    processed_path = os.path.join(PROJECT_ROOT, "data", "processed", "validated_dataset.csv")
    raw_path = os.path.join(PROJECT_ROOT, "data", "raw", "mendeley_biomass_315.csv")
    target_path = processed_path if os.path.exists(processed_path) else raw_path if os.path.exists(raw_path) else None
    if target_path:
        try:
            st.session_state.dataset = pd.read_csv(target_path)
        except Exception:
            pass

if "training_results" not in st.session_state:
    st.session_state.training_results = None
    artifacts_path = os.path.join(PROJECT_ROOT, "artifacts", "training_results.json")
    models_path = os.path.join(PROJECT_ROOT, "models", "training_results.json")
    results_path = artifacts_path if os.path.exists(artifacts_path) else models_path if os.path.exists(models_path) else None
    if results_path and os.path.exists(results_path):
        try:
            with open(results_path, "r") as f:
                st.session_state.training_results = json.load(f)
        except Exception:
            pass


# ─────────────────────────── Helper Functions ──────────────────────

def model_is_trained():
    """Check if a trained model is available."""
    return st.session_state.model_bundle is not None


def dataset_is_loaded():
    """Check if a dataset is loaded."""
    return st.session_state.dataset is not None and len(st.session_state.dataset) > 0


def get_results():
    """Get training results if available."""
    return st.session_state.training_results


def render_metric_card(value, label):
    """Render a styled metric card."""
    st.markdown(f"""
    <div class="metric-card">
        <span class="metric-value">{value}</span>
        <span class="metric-label">{label}</span>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────── Sidebar ───────────────────────────────

with st.sidebar:
    st.markdown("## 🔥 CV Predictor")
    st.markdown("---")

    page = st.radio(
        "Navigation",
        [
            "📊 Overview",
            "🔮 Calorific Value Predictor",
            "📁 Dataset Explorer",
            "📈 Model Performance",
            "🔬 Chemical Engineering Insights",
            "📋 Project Methodology",
            "ℹ️ About & References",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        "<p style='color: #5a7a8a; font-size: 0.7rem; text-align: center;'>"
        "IET Lucknow | B.Tech Chemical Engineering<br>"
        "Mini-Project 2026</p>",
        unsafe_allow_html=True,
    )


# ─────────────────────────── Pages ─────────────────────────────────

# ═══════════════════════════ OVERVIEW ══════════════════════════════
if page == "📊 Overview":
    st.markdown("""
    <div class="main-header">
        <h1>🔥 Machine Learning-Based Prediction of Calorific Value</h1>
        <p>Solid Fuels | Proximate Analysis Data | Supervised Regression</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">Project Objective</div>', unsafe_allow_html=True)
    st.markdown(
        "Develop a machine learning system that predicts the **calorific value** (Higher "
        "Heating Value) of solid fuels using **proximate analysis** parameters: "
        "**Moisture**, **Ash**, **Volatile Matter**, and **Fixed Carbon**."
    )

    # Key metrics
    st.markdown('<div class="section-header">Dashboard Metrics</div>', unsafe_allow_html=True)

    results = get_results()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if dataset_is_loaded():
            render_metric_card(len(st.session_state.dataset), "Validated Samples")
        else:
            render_metric_card("—", "Validated Samples")

    with col2:
        if dataset_is_loaded() and "fuel_type" in st.session_state.dataset.columns:
            n_cats = st.session_state.dataset["fuel_type"].nunique()
            render_metric_card(n_cats, "Fuel Categories")
        else:
            render_metric_card("—", "Fuel Categories")

    with col3:
        if results:
            best = results.get("best_model", {})
            render_metric_card(best.get("name", "—"), "Best Model")
        else:
            render_metric_card("Not Trained", "Model Status")

    with col4:
        if results:
            best = results.get("best_model", {})
            mae = best.get("test_mae")
            if mae is not None:
                render_metric_card(f"{mae:.3f}", "Test MAE (MJ/kg)")
            else:
                render_metric_card("—", "Test MAE (MJ/kg)")
        else:
            render_metric_card("—", "Test MAE (MJ/kg)")

    # Additional metrics row
    col5, col6, col7, col8 = st.columns(4)

    with col5:
        if results:
            best = results.get("best_model", {})
            r2 = best.get("test_r2")
            if r2 is not None:
                render_metric_card(f"{r2:.4f}", "Test R²")
            else:
                render_metric_card("—", "Test R²")
        else:
            render_metric_card("—", "Test R²")

    with col6:
        if results:
            best = results.get("best_model", {})
            rmse = best.get("test_rmse")
            if rmse is not None:
                render_metric_card(f"{rmse:.3f}", "Test RMSE (MJ/kg)")
            else:
                render_metric_card("—", "Test RMSE (MJ/kg)")
        else:
            render_metric_card("—", "Test RMSE (MJ/kg)")

    with col7:
        if results:
            n_models = len(results.get("all_models", {}))
            render_metric_card(n_models, "Models Compared")
        else:
            render_metric_card("—", "Models Compared")

    with col8:
        if results:
            render_metric_card(
                results.get("dataset_info", {}).get("source", "—"),
                "Dataset Source"
            )
        else:
            render_metric_card("—", "Dataset Source")

    # Status and warnings
    st.markdown('<div class="section-header">System Status</div>', unsafe_allow_html=True)

    if not model_is_trained():
        st.warning(
            "⚠️ **Model not trained.** Please run `python -m src.train` from the project "
            "directory to train models before making predictions. See the README for details."
        )
    else:
        st.success("✅ Trained model loaded and ready for predictions.")

    if not dataset_is_loaded():
        st.info(
            "ℹ️ **Dataset not loaded.** Place a compatible CSV/Excel file in `data/raw/` "
            "and run the training pipeline. See `data/README.md` for format requirements."
        )

    # Limitations
    st.markdown('<div class="section-header">Important Limitations</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="warning-box">
        <strong>⚠️ Scientific Disclaimer:</strong><br>
        • Predictions are ML estimates, NOT laboratory measurements.<br>
        • The model is valid only within the domain of its training data.<br>
        • Do not use predictions as a substitute for bomb calorimeter testing.<br>
        • Results depend on the quality and representativeness of the training dataset.<br>
        • Extrapolation beyond training data ranges may produce unreliable results.
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════ PREDICTOR ════════════════════════════════
elif page == "🔮 Calorific Value Predictor":
    st.markdown("""
    <div class="main-header">
        <h1>🔮 Calorific Value Predictor</h1>
        <p>Interactive prediction using proximate analysis parameters</p>
    </div>
    """, unsafe_allow_html=True)

    if not model_is_trained():
        st.error(
            "❌ **Model not available.** Please run `python -m src.train` to train "
            "the model before making predictions."
        )
        st.stop()

    st.markdown('<div class="section-header">Input Parameters</div>', unsafe_allow_html=True)
    st.markdown(
        "Enter the proximate analysis parameters below. All values should be in "
        "**weight percentage (wt%)**. The sum should be approximately 100%."
    )

    col1, col2 = st.columns(2)

    with col1:
        moisture = st.number_input(
            "Moisture Content (%)",
            min_value=0.0, max_value=100.0, value=10.0, step=0.1,
            help="Water content of the fuel as received. Range: 0-70%"
        )
        ash = st.number_input(
            "Ash Content (%)",
            min_value=0.0, max_value=100.0, value=12.0, step=0.1,
            help="Non-combustible mineral residue. Range: 0-60%"
        )

    with col2:
        vm = st.number_input(
            "Volatile Matter (%)",
            min_value=0.0, max_value=100.0, value=38.0, step=0.1,
            help="Gases released during heating. Range: 0-90%"
        )
        fc = st.number_input(
            "Fixed Carbon (%)",
            min_value=0.0, max_value=100.0, value=40.0, step=0.1,
            help="Solid carbon remaining after volatiles are driven off. Range: 0-90%"
        )

    # Composition summary
    total = moisture + ash + vm + fc
    col_sum1, col_sum2 = st.columns(2)
    with col_sum1:
        delta_color = "normal" if abs(total - 100.0) <= 2.0 else "inverse"
        st.metric("Composition Sum", f"{total:.1f}%", delta=f"{total-100:.1f}% from 100%",
                   delta_color=delta_color)
    with col_sum2:
        validation = validate_proximate_composition(moisture, ash, vm, fc)
        if validation["valid"]:
            st.success("✅ Valid composition")
        else:
            for error in validation["errors"]:
                st.error(f"❌ {error}")

    for warning in validation.get("warnings", []):
        st.warning(f"⚠️ {warning}")

    # Predict button
    st.markdown("---")
    if st.button("🔮 **Predict Calorific Value**", type="primary", use_container_width=True):

        if not validation["valid"]:
            st.error("Cannot predict with invalid input. Please correct the errors above.")
        else:
            result = predict_calorific_value(
                moisture=moisture, ash=ash, vm=vm, fc=fc,
                model_bundle=st.session_state.model_bundle,
            )

            if "error" in result:
                st.error(f"❌ Prediction error: {result['error']}")
            else:
                # Display prediction
                st.markdown(f"""
                <div class="prediction-result">
                    <div style="color: #7eb8c9; font-size: 0.85rem; margin-bottom: 0.5rem;">
                        PREDICTED CALORIFIC VALUE (HHV)
                    </div>
                    <div class="prediction-value">{result['predicted_cv_mj']:.3f}</div>
                    <div class="prediction-unit">MJ/kg</div>
                    <div style="margin-top: 1rem; color: #b0c4d0; font-size: 0.9rem;">
                        ≈ <strong>{result['predicted_cv_kcal']:.1f}</strong> kcal/kg
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Prediction details
                col_d1, col_d2 = st.columns(2)
                with col_d1:
                    st.markdown(f"""
                    <div class="info-card">
                        <h3>Prediction Details</h3>
                        <p>
                        <strong>Model:</strong> {result.get('model_name', 'Unknown')}<br>
                        <strong>In Training Domain:</strong> {'Yes ✅' if result.get('in_domain', False) else 'No ⚠️'}<br>
                        <strong>Conversion:</strong> 1 MJ/kg ≈ 238.8459 kcal/kg
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                with col_d2:
                    st.markdown("""
                    <div class="info-card">
                        <h3>⚠️ Important Notice</h3>
                        <p>
                        This prediction is a <strong>machine learning estimate</strong>,
                        not a laboratory measurement. It should not replace standardized
                        calorimetry testing (e.g., bomb calorimeter per ASTM D5865).
                        Accuracy depends on the training data's representativeness.
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                # Warnings
                for w in result.get("warnings", []):
                    st.warning(f"⚠️ {w}")


# ════════════════════════ DATASET EXPLORER ═════════════════════════
elif page == "📁 Dataset Explorer":
    st.markdown("""
    <div class="main-header">
        <h1>📁 Dataset Explorer</h1>
        <p>Explore the training dataset and its characteristics</p>
    </div>
    """, unsafe_allow_html=True)

    if not dataset_is_loaded():
        st.warning(
            "⚠️ No dataset loaded. Run the training pipeline first, or upload a CSV file below."
        )

        # Allow file upload
        uploaded = st.file_uploader("Upload Dataset (CSV)", type=["csv"])
        if uploaded is not None:
            try:
                df = pd.read_csv(uploaded)
                st.session_state.dataset = df
                st.success(f"✅ Loaded {len(df)} samples.")
                st.rerun()
            except Exception as e:
                st.error(f"Error loading file: {e}")

        # Option to generate synthetic data
        if st.button("📋 Generate Synthetic Demo Dataset"):
            df = generate_synthetic_dataset(n_samples=200, seed=42)
            st.session_state.dataset = df
            st.warning("⚠️ Using SYNTHETIC data for demonstration only.")
            st.rerun()

        st.stop()

    df = st.session_state.dataset

    # Dataset overview
    st.markdown('<div class="section-header">Dataset Overview</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card(len(df), "Total Samples")
    with col2:
        render_metric_card(len(df.columns), "Columns")
    with col3:
        render_metric_card(df.isnull().sum().sum(), "Missing Values")
    with col4:
        render_metric_card(df.duplicated().sum(), "Duplicate Rows")

    # Data preview
    st.markdown('<div class="section-header">Data Preview</div>', unsafe_allow_html=True)
    st.dataframe(df.head(20), use_container_width=True)

    # Summary statistics
    st.markdown('<div class="section-header">Summary Statistics</div>', unsafe_allow_html=True)
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if numeric_cols:
        st.dataframe(df[numeric_cols].describe().round(3), use_container_width=True)

    # Distributions
    st.markdown('<div class="section-header">Parameter Distributions</div>', unsafe_allow_html=True)

    proxy_cols = [c for c in ["moisture", "ash", "volatile_matter", "fixed_carbon", "calorific_value"]
                  if c in df.columns]

    if proxy_cols:
        tabs = st.tabs([c.replace("_", " ").title() for c in proxy_cols])
        for tab, col_name in zip(tabs, proxy_cols):
            with tab:
                fig = plot_distribution(df, col_name)
                st.plotly_chart(fig, use_container_width=True)

    # Fuel category distribution
    if "fuel_type" in df.columns:
        st.markdown('<div class="section-header">Fuel Category Distribution</div>', unsafe_allow_html=True)
        col_cat1, col_cat2 = st.columns(2)
        with col_cat1:
            fig = plot_fuel_category_distribution(df)
            st.plotly_chart(fig, use_container_width=True)
        with col_cat2:
            fig = plot_cv_boxplot_by_fuel(df)
            st.plotly_chart(fig, use_container_width=True)

    # Correlation heatmap
    st.markdown('<div class="section-header">Correlation Analysis</div>', unsafe_allow_html=True)
    st.markdown(
        "_Note: Correlations indicate statistical associations, not causal relationships._"
    )
    if len(numeric_cols) >= 2:
        fig = plot_correlation_heatmap(df[numeric_cols])
        st.plotly_chart(fig, use_container_width=True)

    # Download
    st.markdown('<div class="section-header">Export Data</div>', unsafe_allow_html=True)
    csv = df.to_csv(index=False)
    st.download_button(
        "📥 Download Dataset (CSV)",
        csv,
        "dataset_export.csv",
        "text/csv",
    )


# ════════════════════════ MODEL PERFORMANCE ════════════════════════
elif page == "📈 Model Performance":
    st.markdown("""
    <div class="main-header">
        <h1>📈 Model Performance</h1>
        <p>Evaluation results and model comparison</p>
    </div>
    """, unsafe_allow_html=True)

    results = get_results()

    if not results:
        st.warning(
            "⚠️ No training results available. Run `python -m src.train` to train and evaluate models."
        )
        st.stop()

    # Model comparison table
    st.markdown('<div class="section-header">Model Comparison</div>', unsafe_allow_html=True)

    all_models = results.get("all_models", {})
    if all_models:
        comparison_data = []
        for name, metrics in all_models.items():
            comparison_data.append({
                "Model": name,
                "R²": metrics.get("test_r2", np.nan),
                "MAE (MJ/kg)": metrics.get("test_mae", np.nan),
                "RMSE (MJ/kg)": metrics.get("test_rmse", np.nan),
                "CV R² (mean)": metrics.get("cv_r2_mean", np.nan),
                "CV R² (std)": metrics.get("cv_r2_std", np.nan),
            })
        comparison_df = pd.DataFrame(comparison_data)
        comparison_df = comparison_df.sort_values("MAE (MJ/kg)")

        # Highlight best model
        best_name = results.get("best_model", {}).get("name", "")
        st.dataframe(
            comparison_df.style.apply(
                lambda x: ["background-color: rgba(0, 212, 170, 0.15)" if x["Model"] == best_name
                           else "" for _ in x],
                axis=1
            ).format({
                "R²": "{:.4f}",
                "MAE (MJ/kg)": "{:.4f}",
                "RMSE (MJ/kg)": "{:.4f}",
                "CV R² (mean)": "{:.4f}",
                "CV R² (std)": "{:.4f}",
            }),
            use_container_width=True,
        )

        st.info(f"🏆 **Best model:** {best_name} (selected based on cross-validation performance)")

        # Model comparison chart
        st.markdown('<div class="section-header">Visual Comparison</div>', unsafe_allow_html=True)

        metric_choice = st.selectbox(
            "Select metric for comparison",
            ["MAE (MJ/kg)", "RMSE (MJ/kg)", "R²"],
        )
        fig = plot_model_comparison(comparison_df, metric=metric_choice)
        st.plotly_chart(fig, use_container_width=True)

    # Actual vs Predicted plot
    best_data = results.get("best_model", {})
    if "y_test" in best_data and "y_pred" in best_data:
        st.markdown('<div class="section-header">Actual vs Predicted (Best Model)</div>',
                    unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            fig = plot_actual_vs_predicted(
                np.array(best_data["y_test"]),
                np.array(best_data["y_pred"]),
                best_data.get("name", "Best Model"),
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = plot_residuals(
                np.array(best_data["y_test"]),
                np.array(best_data["y_pred"]),
                best_data.get("name", "Best Model"),
            )
            st.plotly_chart(fig, use_container_width=True)

    # Feature importance
    if "feature_importance" in best_data and best_data["feature_importance"]:
        st.markdown('<div class="section-header">Feature Importance</div>', unsafe_allow_html=True)
        importance_df = pd.DataFrame(best_data["feature_importance"])
        fig = plot_feature_importance(importance_df)
        st.plotly_chart(fig, use_container_width=True)

    # R² interpretation
    st.markdown('<div class="section-header">Understanding the Metrics</div>', unsafe_allow_html=True)

    st.markdown("""
    | Metric | Formula | Interpretation |
    |--------|---------|----------------|
    | **R²** | 1 - SS_res/SS_tot | Proportion of variance explained. 1.0 = perfect, 0.0 = mean predictor, <0 = worse than mean |
    | **MAE** | mean(\\|y - ŷ\\|) | Average absolute prediction error in MJ/kg |
    | **RMSE** | √(mean((y - ŷ)²)) | Root mean squared error; penalizes large errors more than MAE |

    > **Note:** A negative R² means the model performs worse than simply predicting the
    > training set mean for every sample. This can happen with small datasets, inappropriate
    > model complexity, or when training and test distributions differ substantially.
    """)


# ════════════════════════ CHEMICAL ENGINEERING ═════════════════════
elif page == "🔬 Chemical Engineering Insights":
    st.markdown("""
    <div class="main-header">
        <h1>🔬 Chemical Engineering Insights</h1>
        <p>Understanding proximate analysis and calorific value</p>
    </div>
    """, unsafe_allow_html=True)

    # Proximate Analysis Overview
    st.markdown('<div class="section-header">Proximate Analysis</div>', unsafe_allow_html=True)

    st.markdown("""
    Proximate analysis is the most commonly used method for characterizing solid fuels.
    It determines four key parameters that describe the fuel's composition:
    """)

    st.latex(r"\text{Moisture} + \text{Ash} + \text{Volatile Matter} + \text{Fixed Carbon} \approx 100\%")

    st.markdown("""
    This relationship holds on an **as-received basis**. On a **dry basis**, moisture is
    excluded, and the remaining three components sum to approximately 100%.
    """)

    # Individual parameters
    tabs = st.tabs(["💧 Moisture", "ite Ash", "🔥 Volatile Matter", "⬛ Fixed Carbon"])

    with tabs[0]:
        st.markdown("""
        <div class="info-card">
            <h3>💧 Moisture Content</h3>
            <p>
            Moisture is the water content of the fuel. During combustion, energy is consumed
            to heat and evaporate this water, which <strong>reduces the useful heating value</strong>
            on an as-received basis.<br><br>

            <strong>Effect on Calorific Value:</strong> Higher moisture → lower effective CV.
            The energy required for vaporization (latent heat ~2.26 MJ/kg of water) directly
            reduces the net energy available from combustion.<br><br>

            <strong>Typical Ranges:</strong><br>
            • Anthracite coal: 1-5%<br>
            • Bituminous coal: 2-15%<br>
            • Lignite/brown coal: 25-45%<br>
            • Wood biomass: 10-60%<br>
            • Air-dried biomass: 5-15%<br><br>

            <strong>Determination:</strong> ASTM D3173 — Heating sample at 104-110°C until
            constant weight.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with tabs[1]:
        st.markdown("""
        <div class="info-card">
            <h3>�ite Ash Content</h3>
            <p>
            Ash is the <strong>non-combustible mineral residue</strong> remaining after complete
            combustion. It consists primarily of metal oxides (SiO₂, Al₂O₃, Fe₂O₃, CaO, etc.).<br><br>

            <strong>Effect on Calorific Value:</strong> Higher ash content reduces the
            combustible fraction of the fuel, thereby decreasing the calorific value per unit
            mass. The actual impact depends on mineral composition.<br><br>

            <strong>Typical Ranges:</strong><br>
            • High-quality coal: 3-10%<br>
            • Average coal: 10-25%<br>
            • Biomass: 0.5-15%<br>
            • Rice husk: 15-25%<br><br>

            <strong>Determination:</strong> ASTM D3174 — Heating sample to 700-750°C.
            The residue mass gives the ash content.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with tabs[2]:
        st.markdown("""
        <div class="info-card">
            <h3>🔥 Volatile Matter (VM)</h3>
            <p>
            Volatile matter comprises the gases and vapors released when a fuel is heated in
            the absence of air (typically at 900-950°C). These include hydrocarbons, hydrogen,
            CO, CO₂, tar, and water vapor from decomposition.<br><br>

            <strong>Effect on Calorific Value:</strong> VM contributes to energy content through
            combustible gases. However, high VM does not always mean high CV — the composition
            of volatiles matters. VM affects ignition characteristics, flame stability, and
            combustion rate.<br><br>

            <strong>Typical Ranges:</strong><br>
            • Anthracite: 2-8%<br>
            • Bituminous coal: 20-45%<br>
            • Lignite: 25-50%<br>
            • Biomass: 60-85% (dry basis)<br><br>

            <strong>Determination:</strong> ASTM D3175 — Heating sample at 950°C for 7 minutes
            in a covered crucible. Weight loss minus moisture gives VM.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with tabs[3]:
        st.markdown("""
        <div class="info-card">
            <h3>⬛ Fixed Carbon (FC)</h3>
            <p>
            Fixed carbon is the solid combustible residue remaining after moisture, ash, and
            volatile matter are driven off. It is <strong>calculated by difference</strong>
            in standard proximate analysis — it is NOT directly measured.<br><br>

            <strong>Calculation:</strong><br>
            FC (as-received) = 100% - Moisture - Ash - VM<br>
            FC (dry basis) = 100% - Ash - VM<br><br>

            <strong>Important:</strong> Fixed carbon is NOT the same as elemental carbon
            measured by ultimate analysis. FC includes some hydrogen and other elements
            bonded in the char matrix.<br><br>

            <strong>Effect on Calorific Value:</strong> Generally, higher FC is associated
            with higher CV because carbon has a high heat of combustion (~32.8 MJ/kg for
            elemental carbon). FC determines char combustion characteristics.<br><br>

            <strong>Typical Ranges:</strong><br>
            • Anthracite: 75-90%<br>
            • Bituminous coal: 40-70%<br>
            • Lignite: 25-35%<br>
            • Biomass: 5-25% (dry basis)
            </p>
        </div>
        """, unsafe_allow_html=True)

    # HHV vs LHV
    st.markdown('<div class="section-header">Higher vs Lower Heating Value</div>',
                unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="info-card">
            <h3>HHV (Higher Heating Value)</h3>
            <p>
            Also called <strong>Gross Calorific Value (GCV)</strong>. Includes the latent
            heat of vaporization of water produced during combustion. Measured by a bomb
            calorimeter at constant volume.<br><br>
            <strong>This project uses HHV as the prediction target.</strong>
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-card">
            <h3>LHV (Lower Heating Value)</h3>
            <p>
            Also called <strong>Net Calorific Value (NCV)</strong>. Excludes the latent
            heat of vaporization — assumes water exits as vapor. More relevant for
            practical combustion systems where exhaust gases leave above 100°C.<br><br>
            <strong>LHV = HHV - latent heat of water produced</strong>
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.info(
        "**Unit conversion:** 1 MJ/kg ≈ 238.8459 kcal/kg. "
        "This project uses MJ/kg as the standard internal unit."
    )

    # Analytical Basis
    st.markdown('<div class="section-header">Analytical Basis</div>', unsafe_allow_html=True)

    st.markdown("""
    | Basis | Description | Sum Constraint |
    |-------|-------------|----------------|
    | **As-received (ar)** | Includes all moisture | M + A + VM + FC = 100% |
    | **Air-dried (ad)** | Equilibrated with lab air | Similar to ar, lower M |
    | **Dry (d)** | Moisture-free | A + VM + FC = 100% |
    | **Dry ash-free (daf)** | No moisture or ash | VM + FC = 100% |

    > **Critical:** Never mix values from different bases without proper conversion.
    > The Mendeley dataset used in this project reports values on a **dry basis**.
    """)


# ════════════════════════ METHODOLOGY ═════════════════════════════
elif page == "📋 Project Methodology":
    st.markdown("""
    <div class="main-header">
        <h1>📋 Project Methodology</h1>
        <p>Machine learning pipeline and scientific approach</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    ### Machine Learning Pipeline

    This project follows a standard supervised regression workflow:

    1. **Data Collection** — Curated dataset from published literature
    2. **Data Validation** — Check physical plausibility, detect anomalies
    3. **Preprocessing** — Clean, standardize, create feature matrix
    4. **Train/Test Split** — 80/20 stratified split with fixed random seed (42)
    5. **Model Training** — Train 6 regression models + baseline
    6. **Cross-Validation** — 5-fold CV on training data for model selection
    7. **Model Selection** — Choose best model based on CV performance
    8. **Final Evaluation** — Evaluate selected model on held-out test set
    9. **Deployment** — Save model + preprocessor for inference

    ### Models Implemented

    | Model | Type | Key Characteristics |
    |-------|------|-------------------|
    | Mean Baseline | Baseline | Always predicts training mean |
    | Linear Regression | Linear | y = Xβ + ε, assumes linearity |
    | Ridge Regression | Linear (regularized) | L2 penalty prevents overfitting |
    | Decision Tree | Tree-based | Recursive partitioning, interpretable |
    | Random Forest | Ensemble (bagging) | Multiple trees, reduces variance |
    | Extra Trees | Ensemble (random) | Random splits, more randomization |
    | Gradient Boosting | Ensemble (boosting) | Sequential error correction |

    ### Feature Engineering

    **Base features:**
    - Moisture (%), Ash (%), Volatile Matter (%), Fixed Carbon (%)

    **Interaction features (optional):**
    - VM/FC ratio — Indicates fuel reactivity
    - Combustible ratio: (VM + FC) / (Moisture + Ash + 0.01) — Energy-bearing fraction

    ### Evaluation Protocol

    - **Primary metric for selection:** Cross-validated MAE (lower is better)
    - **Final test metrics:** R², MAE, RMSE (all reported in MJ/kg)
    - **Test set is never used during model selection**
    - **Reproducible:** All random seeds fixed at 42

    ### Scientific Integrity

    - No data leakage: preprocessing fitted only on training data
    - Baseline comparison: ML models compared against mean predictor
    - Honest evaluation: negative R² values reported and explained
    - Domain validation: predictions warn when inputs are outside training range
    - Clear labeling: synthetic data never presented as experimental results
    """)


# ════════════════════════ ABOUT & REFERENCES ══════════════════════
elif page == "ℹ️ About & References":
    st.markdown("""
    <div class="main-header">
        <h1>ℹ️ About & References</h1>
        <p>Project information, references, and acknowledgments</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    ### Project Information

    **Title:** Machine Learning-Based Prediction of Calorific Value of Solid Fuels
    Using Proximate Analysis Data

    **Institution:** Institute of Engineering and Technology (IET), Lucknow, U.P., India

    **Department:** Chemical Engineering

    **Level:** B.Tech Mini-Project

    **Academic Year:** 2026

    ---

    ### Dataset

    **Primary Dataset:**
    Nakimuli, C.N.; Kawuma, S.; Okot, D.K.; Kaggwa, F.; De Greef, J.; Vanierschot, M.
    (2026). "Biomass Dataset for Higher Heating Value Prediction: Proximate and Ultimate
    Analysis of 315 Heterogeneous Biomass Samples Across Six Feedstock Categories."
    Mendeley Data, V3. DOI: [10.17632/5xswr8yp34.3](https://doi.org/10.17632/5xswr8yp34.3)

    **License:** CC BY 4.0

    ---

    ### Key References

    1. Channiwala, S.A. & Parikh, P.P. (2002). "A unified correlation for estimating
       HHV of solid, liquid and gaseous fuels." *Fuel*, 81(8), 1051-1063.

    2. Parikh, J., Channiwala, S.A. & Ghosal, G.K. (2005). "A correlation for
       calculating HHV from proximate analysis of solid fuels." *Fuel*, 84(5), 487-494.

    3. Nhuchhen, D.R. & Salam, P.A. (2012). "Estimation of higher heating value of
       biomass from proximate analysis: A new approach." *Fuel*, 99, 55-63.

    4. Pedregosa, F. et al. (2011). "Scikit-learn: Machine Learning in Python."
       *Journal of Machine Learning Research*, 12, 2825-2830.

    ---

    ### Technology Stack

    | Component | Technology | Version |
    |-----------|-----------|---------|
    | Language | Python | 3.13+ |
    | ML Framework | scikit-learn | 1.9+ |
    | Data Processing | pandas, NumPy | Latest |
    | Visualization | Plotly | 7.x |
    | Web Framework | Streamlit | 1.66+ |
    | Testing | pytest | 9.x |

    ---

    ### Disclaimer

    This application is an educational project developed for academic purposes.
    Predictions are machine learning estimates based on literature-compiled data
    and should not replace standardized laboratory testing methods. The developers
    make no warranty regarding the accuracy of predictions for any specific fuel
    sample or application.
    """)
