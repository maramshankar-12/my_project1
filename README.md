# Urban Flood Nowcasting Assistant (P06)

## CSE276: Artificial Intelligence Foundations — CA1 Project

**SIH 2026 Mapping:** SIH26085 — Urban Flood Nowcasting System (Drainage and Rainfall Coupling)

---

### Problem Statement
Heavy rainfall can produce localized flooding faster than manual monitoring systems can respond. This project builds a **short-horizon flood-risk predictor** using rainfall, drainage, and terrain features.

### Features
- **Synthetic Data Generation**: Physics-inspired urban flood simulation on a grid
- **5 ML Models Compared**: Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, MLP Neural Network
- **Comprehensive Evaluation**: Accuracy, Precision, Recall, F1, ROC-AUC, Confusion Matrices
- **Interactive Dashboard**: Streamlit app with live flood-risk prediction and map visualization

---

### Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the full pipeline (generate data → train → evaluate → visualize)
python main.py

# 3. Launch the interactive dashboard
streamlit run app/dashboard.py
```

### Project Structure
```
├── main.py                    # End-to-end pipeline
├── requirements.txt
├── data/                      # Generated datasets
├── src/
│   ├── data_generation.py     # Synthetic dataset generator
│   ├── preprocessing.py       # Feature engineering & splits
│   ├── evaluation.py          # Metrics & model comparison
│   ├── visualization.py       # Charts, maps, plots
│   └── models/
│       ├── baseline.py        # Logistic Regression, Decision Tree
│       ├── ensemble.py        # Random Forest, Gradient Boosting, XGBoost
│       └── neural_net.py      # MLP Neural Network
├── app/
│   └── dashboard.py           # Streamlit dashboard
└── results/figures/           # Generated plots
```

### Dataset
A physics-inspired synthetic dataset simulating a 50×50 urban grid with:
- **Terrain**: elevation, slope, imperviousness, soil type
- **Drainage**: capacity, distance to waterbody
- **Rainfall**: intensity, duration, cumulative, antecedent moisture
- **Temporal**: hour of day, season
- **Target**: 4-class flood risk (None/Low/Moderate/High) + binary flood label

### Models & Evaluation
| Model | Type | Purpose |
|---|---|---|
| Logistic Regression | Baseline | Linear decision boundary reference |
| Decision Tree | Baseline | Interpretable rule-based predictor |
| Random Forest | Ensemble | Bagging with feature importance |
| Gradient Boosting | Ensemble | Sequential error correction |
| MLP Neural Network | Deep Learning | Non-linear pattern capture |

### Tech Stack
Python 3.10+ • scikit-learn • XGBoost • pandas • numpy • matplotlib • seaborn • Streamlit • folium

### Team
CSE276 — AI Foundations CA1 Project Group

### License
Academic use only.
