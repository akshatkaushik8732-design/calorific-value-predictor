# Machine Learning-Based Prediction of Calorific Value of Solid Fuels Using Proximate Analysis Data

An end-to-end Machine Learning and Chemical Engineering mini-project developed for undergraduate B.Tech Chemical Engineering at the **Institute of Engineering and Technology (IET), Lucknow, Uttar Pradesh, India**.

---

## 1. Project Overview

Calorific value (Higher Heating Value / Gross Calorific Value) is the primary property governing the energy content, commercial valuation, and combustion performance of solid fuels (coal, lignite, biomass, agricultural residues). While standard experimental measurement requires an oxygen bomb calorimeter (ASTM D5865 / ASTM E711), the procedure is labor-intensive, time-consuming, and demands specialized instrumentation.

In contrast, **proximate analysis** is rapid, economical, and routinely conducted in industrial plants. It quantifies four primary parameters:
1. **Moisture Content (%)**
2. **Ash Content (%)**
3. **Volatile Matter (%)**
4. **Fixed Carbon (%)**

This project implements a verified, reproducible supervised machine learning regression pipeline to predict fuel calorific value from proximate analysis constituents, bench-marking 6 scikit-learn regression models alongside a mean baseline.

---

## 2. Chemical Engineering Fundamentals

### 2.1 The Mass Balance Relationship
On an **as-received basis ($ar$)**, proximate constituents satisfy the constant-sum closure relationship:
$$\text{Moisture} + \text{Ash} + \text{Volatile Matter} + \text{Fixed Carbon} \approx 100\%$$

On a **dry basis ($db$)**, moisture is $0\%$, yielding:
$$\text{Ash} + \text{Volatile Matter} + \text{Fixed Carbon} \approx 100\%$$

### 2.2 Constituent Impacts on Calorific Value
- **Fixed Carbon:** Solid char fraction (carbonaceous matrix with combustion enthalpy $\Delta H_c^\circ \approx 32.79\text{ MJ/kg}$). Primary positive driver of energy content.
- **Volatile Matter:** Combustible and non-combustible gases evolved during devolatilization at 950°C. Promotes rapid ignition and high flame velocity.
- **Ash Content:** Non-combustible inorganic mineral matter (silicates, aluminates, carbonates). Acts as an inert diluent and endothermic heat sink.
- **Moisture Content:** Absorbs sensible and latent heat of vaporization ($\lambda_w \approx 2.26\text{ MJ/kg}$), directly reducing net useful thermal yield.

### 2.3 Unit Conventions
- Standard internal scientific unit: **$\text{MJ/kg}$**
- Engineering conversion factor:
  $$1\text{ MJ/kg} \approx 238.8459\text{ kcal/kg} \approx 429.923\text{ Btu/lb}$$

---

## 3. Dataset & Provenance

The system trains on an authentic, peer-reviewed dataset from **Mendeley Data**:
- **Title:** "Biomass Dataset for Higher Heating Value Prediction: Proximate and Ultimate Analysis of 315 Heterogeneous Biomass Samples Across Six Feedstock Categories"
- **Authors:** Nakimuli, C. N., Kawuma, S., Okot, D. K., Kaggwa, F., De Greef, J., Vanierschot, M. (2026)
- **Repository DOI:** [10.17632/5xswr8yp34.3](https://doi.org/10.17632/5xswr8yp34.3)
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Samples:** 315 raw literature observations across 6 feedstock groups (wood, grasses, shells, residues, manure, straw/cobs).
- **Validation Audit:** Evaluated against physical boundary constraints and mass balance ($|M + Ash + VM + FC - 100| \le 2.0\%$). Yields **267 validated, physically plausible samples**; 48 anomalous literature samples are strictly quarantined.

A realistic synthetic data generation module (`src/data_loader.py`) is also provided as a fallback if offline access is required.

---

## 4. Repository Architecture

```
calorific-value-predictor/
├── app.py                      # Interactive Streamlit scientific dashboard
├── requirements.txt            # Pinned, compatible package dependencies
├── README.md                   # This comprehensive execution guide
├── .gitignore                  # Git exclusions for models, logs, cache
├── pytest.ini                  # Pytest configuration excluding virtualenvs
│
├── data/
│   ├── README.md               # Dataset documentation and format standards
│   ├── raw/                    # Raw source files (mendeley_biomass_315.csv)
│   └── processed/              # Screened, validated dataset (validated_dataset.csv)
│
├── models/
│   ├── README.md               # Model serialization documentation
│   ├── best_model.joblib       # Persisted production model bundle
│   └── training_results.json   # Machine-readable evaluation benchmarks
│
├── notebooks/
│   └── exploratory_analysis.ipynb # Jupyter notebook for EDA and prototyping
│
├── src/
│   ├── __init__.py             # Package initialization
│   ├── data_loader.py          # Data ingestion, schema standardization, synthesis
│   ├── validation.py           # Physical plausibility & mass balance auditing
│   ├── preprocessing.py        # Leak-free transformer and feature engineering
│   ├── train.py                # 5-fold CV training pipeline & model selection
│   ├── evaluate.py             # R2, MAE, RMSE metrics & feature importance
│   ├── predict.py              # Inference engine with domain boundary checking
│   └── visualizations.py       # Dark-theme Plotly engineering visualizations
│
├── tests/
│   ├── test_validation.py      # Automated tests for data sanity & tolerances
│   ├── test_preprocessing.py   # Automated tests for transformers & splitting
│   └── test_prediction.py      # Automated tests for inference & unit conversion
│
├── reports/
│   ├── mini_project_report.md  # Comprehensive academic project report (23 sections)
│   ├── literature_review.md    # In-depth survey of empirical vs ML models
│   ├── viva_questions.md       # 35 technical viva questions with detailed answers
│   └── presentation_outline.md # 20-slide structured defense presentation
│
└── artifacts/
    ├── README.md               # Artifact directory notes
    ├── training_results.json   # Synchronized training evaluation benchmarks
    └── .gitkeep                # Directory marker
```

---

## 5. Getting Started (Windows Execution)

### Step 1: Create a Python Virtual Environment
Open PowerShell or Command Prompt in the project root:

```powershell
# Using Python 3.10, 3.11, 3.12, or 3.13
python -m venv .venv

# Activate the virtual environment
.\.venv\Scripts\Activate.ps1
```

*(If execution policy blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first).*

### Step 2: Install Dependencies
Install all required dependencies from the pinned `requirements.txt`:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Run Automated Tests
Execute the test suite to verify module integrity:

```powershell
python -m pytest tests/
```
*Expected: 55 passed in under 2 seconds.*

### Step 4: Train Regression Models
Run the end-to-end training and cross-validation pipeline:

```powershell
python -m src.train
```
This command:
1. Loads and standardizes `data/raw/mendeley_biomass_315.csv`.
2. Filters out samples violating mass balance and physical bounds.
3. Derives thermochemical interaction features ($VM/FC$ ratio, Fuel ratio, Combustible ratio).
4. Conducts 5-fold cross-validation across 6 regression models + Mean Baseline.
5. Selects the best performing model based on CV MAE.
6. Persists `models/best_model.joblib` and `artifacts/training_results.json`.

To train on custom data:
```powershell
python -m src.train --data-path path/to/your_data.csv
```

### Step 5: Launch the Streamlit Application
Start the interactive scientific dashboard:

```powershell
streamlit run app.py
```
Open `http://localhost:8501` in your browser.

---

## 6. Model Benchmark Results (Actual Execution)

Evaluated on a 20% held-out test set ($N=54$) using 5-fold cross-validation on training data ($N=213$):

| Model Architecture | 5-Fold CV R² | Test R² | Test MAE (MJ/kg) | Test RMSE (MJ/kg) | Status |
|:---|:---:|:---:|:---:|:---:|:---:|
| **Linear Regression** | $0.168 \pm 0.635$ | **0.5801** | **1.1164** | **1.3956** | 🏆 Best Model |
| **Ridge Regression** | $0.124 \pm 0.703$ | **0.5704** | **1.1375** | **1.4116** | Competitive |
| **Extra Trees** | $0.348 \pm 0.172$ | 0.3756 | 1.3079 | 1.7017 | Ensemble |
| **Random Forest** | $0.406 \pm 0.129$ | 0.3547 | 1.3470 | 1.7300 | High CV Stability |
| **Gradient Boosting** | $0.288 \pm 0.112$ | 0.3249 | 1.3905 | 1.7695 | Ensemble |
| **Decision Tree (CART)**| $0.1788 \pm 0.127$ | 0.1742 | 1.5908 | 1.9570 | Overfits |
| **Mean Baseline** | $-0.023 \pm 0.029$ | -0.0043 | 1.6814 | 2.1582 | Reference Floor |

*Insight:* Linear models with thermochemical interaction ratios achieve the lowest prediction error, as first-order enthalpy conservation dominates the biomass heating value relationship over moderate constituent ranges.

---

## 7. How to Make Predictions

### In Python:
```python
from src.predict import predict_calorific_value

# Proximate analysis of rice husk (dry basis)
result = predict_calorific_value(
    moisture=0.0,
    ash=16.5,
    vm=65.2,
    fc=18.3,
    basis="dry"
)

print(f"Predicted HHV: {result['predicted_cv_mj']} MJ/kg")
print(f"Predicted HHV: {result['predicted_cv_kcal']} kcal/kg")
print(f"Model Used: {result['model_name']}")
print(f"In Domain: {result['in_domain']}")
```

### In the Web Dashboard:
1. Navigate to **🔮 Calorific Value Predictor** in the sidebar.
2. Enter Moisture, Ash, Volatile Matter, and Fixed Carbon.
3. Observe live composition sum validation ($M+A+VM+FC \approx 100\%$).
4. Click **Predict Calorific Value** to view dual-unit results with domain checking.

---

## 8. Deployment Options

### 8.1 Instant Netlify Deployment
The repository includes a production-ready static build inside the `public/` directory configured with [`netlify.toml`](./netlify.toml):
1. **Netlify Drop (30 Seconds, No Code):** Open [app.netlify.com/drop](https://app.netlify.com/drop) and drag the `public/` folder directly onto the page.
2. **Netlify CLI:** Run `npx netlify-cli deploy --prod --dir=public`.
3. **GitHub + Netlify:** Connect the repository to Netlify; it auto-publishes `public/`.
See [`DEPLOY_NETLIFY.md`](./DEPLOY_NETLIFY.md) for full instructions.

### 8.2 Streamlit Community Cloud
To host the persistent native Python Streamlit server on the web for free:
1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect your repository with entrypoint `app.py`.

---

## 9. Academic Deliverables

Complete project documentation is organized in `reports/`:
- **`reports/mini_project_report.md`**: Full 23-section B.Tech mini-project report formatted for academic submission.
- **`reports/literature_review.md`**: Comprehensive literature review analyzing empirical correlations (Channiwala & Parikh, Parikh et al., Nhuchhen & Salam) and modern machine learning approaches.
- **`reports/viva_questions.md`**: 35 detailed viva questions and answers covering fuel characterization, bomb calorimetry, thermodynamics, regression theory, and model diagnostics.
- **`reports/presentation_outline.md`**: 20-slide structured defense presentation outline.

---

## 9. Limitations & Boundary Conditions

1. **Analytical Basis:** The primary Mendeley dataset is reported on a **dry basis ($db$)**. For as-received fuels, moisture is standardized to zero during model prediction.
2. **Domain Boundary:** The trained model is valid for interpolation within the biomass domain ($\text{Ash}: 0.2\text{--}49\%$, $\text{VM}: 42\text{--}88\%$, $\text{FC}: 4\text{--}35\%$). High-rank coals ($\text{FC} > 70\%$) or anthracites extrapolate beyond this training envelope.
3. **Regulatory Status:** Machine learning estimates are soft sensors for screening and blending optimization; they do **not** legally supersede certified oxygen bomb calorimetry testing (ASTM D5865) for commercial fuel trading contracts.
