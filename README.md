# League of Legends Match Winner Prediction

A machine learning project that predicts the winner of League of Legends ranked matches using early-game and mid-game features.

## 📋 Project Overview

This project analyzes League of Legends match data to predict game outcomes at different stages:
- **Early Game Model (A1)**: Predicts winners using first blood, first tower, first dragon, and first Rift Herald
- **Mid Game Model (A2)**: Predicts winners using objective control differences (towers, dragons, barons, Rift Heralds)
- **Interpretability Model (B)**: Explains which features most influence match outcomes

## 📁 Project Structure

```
python project/
├── Exploratory_Data_Analysis_(EDA) (1).ipynb     # Data exploration and cleaning
├── Model_A1_Early_Game_Winner_Prediction (1).ipynb  # Early-game prediction
├── Model_A2_Mid_Game_Winner_Prediction (1).ipynb   # Mid-game prediction
├── Model_B_Explanation_&_Interpretability (1).ipynb # Feature importance analysis
├── game data/
│   ├── games.csv                                 # Raw match data
│   ├── games_cleaned.csv                        # Cleaned data (generated)
│   ├── champion_info.json
│   ├── champion_info_2.json
│   └── summoner_spell_info.json
├── models/                                       # Trained models (generated)
│   ├── ensemble_early_game.pkl
│   ├── ensemble_mid_game.pkl
│   ├── interpretability_logreg.pkl
│   └── interpretability_rf.pkl
├── config.py                                     # Configuration settings
├── utils.py                                      # Helper functions
├── demo_prediction.py                            # Usage examples
├── setup_check.py                                # Setup validator
├── requirements.txt                              # Python dependencies
├── .gitignore                                    # Git ignore rules
├── README.md                                     # This file
├── QUICK_START.md                                # Quick start guide
└── PROJECT_ISSUES.md                             # Known issues & fixes
```

## 🚀 Getting Started

### Prerequisites

### Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Validate setup:**
   ```bash
   python setup_check.py
   ```

3. **Run notebooks in order:**
   - Start with `Exploratory_Data_Analysis_(EDA) (1).ipynb` to generate cleaned data
   - Then run model notebooks (A1, A2, B) in any order

## 🚀 Run the API
1. Ensure trained models exist in `models/` (expected: `ensemble_early_game.pkl`, `ensemble_mid_game.pkl`).
2. Start the server:
    ```bash
    uvicorn api:app --reload
    ```
3. Sample requests:
    - Early game:
       ```bash
       curl -X POST http://localhost:8000/predict/early \
          -H "Content-Type: application/json" \
          -d '{"firstBlood":1,"firstTower":1,"firstDragon":0,"firstRiftHerald":1}'
       ```
    - Mid game:
       ```bash
       curl -X POST http://localhost:8000/predict/mid \
          -H "Content-Type: application/json" \
          -d '{"tower_diff":3,"dragon_diff":1,"baron_diff":1,"riftHerald_diff":0}'
       ```

4.**New:** Data quality validation, win rate analysis, advantage distributions
- Creates cleaned dataset for modeling
- **Output:** `game data/games_cleaned.csv`

### 2. Model A1: Early Game Prediction
- Uses binary early-game indicators (first objectives)
- Implements feature engineering (objective counts, snowball indicators)
- Trains Logistic Regression with hyperparameter tuning
- **New:** ROC curves, confusion matrices, feature importance plots, learning curves
- **Metrics:** Accuracy, ROC-AUC, detailed classification report

### 3. Model A2: Mid Game Prediction
- Uses objective difference features (Team1 - Team2)
- Trains both Logistic Regression and Random Forest
- Performs hyperparameter optimization with GridSearchCV
- **New:** Model comparison dashboard, dual confusion matrices, side-by-side ROC curves
- **Metrics:** Accuracy, ROC-AUC, Classification Report

### 4. Model B: Explanation & Interpretability
- Analyzes feature importance using Random Forest
- Extracts and visualizes Logistic Regression coefficients
- Identifies which objectives most influence match outcomes
- **New:** Enhanced visualizations with domain insightll indicators)
- Trains Logistic Regression with hyperparameter tuning
- **Metrics:** Accuracy, ROC-AUC

### 3. Model A2: Mid Game Prediction
- Uses objective difference features (Team1 - Team2)
- Trains both Logistic Regression and Random Forest
- Performs hyperparameter optimization with GridSearchCV
- **Metrics:** Accuracy, ROC-AUC, Classification Report

### 4. Model B: Explanation & Interpretability
- Analyzes feature importance using Random Forest
- Extracts and visualizes Logistic Regression coefficients
- Identifies which objectives most influence match outcomes

## 🔍 Key Features

- **Data Quality:** Duplicate detection and removal, automated validation
- **Feature Engineering:** Objective differences, snowball indicators, weighted scores
- **Model Selection:** Logistic Regression vs Random Forest comparison
- **Hyperparameter Tuning:** GridSearchCV with 5-fold cross-validation
- **Model Evaluation:** Accuracy, ROC-AUC, Confusion Matrices, Classification Reports
- **Interpretability:** Coefficient analysis and feature importance rankings
- **Visualizations:** ROC curves, learning curves, cross-validation plots, feature distributions
- **Model Persistence:** Automatic save/load with joblib
- **Prediction API:** Easy-to-use functions for real-time predictions
- **Demo Script:** Working examples showing model usage

## 🧪 Testing

- Unit tests: `pytest`
- API smoke (server must be running): `python smoke_test_api.py` (uses `LOL_API_URL` env var or defaults to `http://localhost:8000`)

## ⚠️ Known Issues & Future Improvements

### Current Notes:
1. API expects `models/ensemble_early_game.pkl` and `models/ensemble_mid_game.pkl` to exist locally (not tracked in git).
2. Large raw data files in `game data/` should stay out of version control; fetch or regenerate locally.
3. No container or CI pipeline yet; manual `uvicorn` run and `pytest` are the current flows.

### Suggested Improvements:
- Add CI (lint + pytest) and pre-commit hooks.
- Provide a Dockerfile/Compose for API + model artifacts.
- Add lightweight auth/rate limiting on the API if exposed publicly.
- Serve SHAP/feature importance endpoints for interpretability.
- Publish a small synthetic sample dataset for quick local runs.

## 📈 Model Performance Expectations

Based on the saved outputs in notebooks:
- **Early Game Model (A1):** Moderate accuracy (early signals are noisy)
- **Mid Game Model (A2):** High accuracy (objective differences are strong predictors)
- **Interpretability Model (B):** Clear feature importance rankings

## 🛠️ Technical Details

- **Train/Test Split:** 80/20 with stratification
- **Scaling:** StandardScaler for numerical features
- **Cross-Validation:** 5-fold CV for hyperparameter tuning
- **Scoring Metric:** ROC-AUC (handles imbalanced classes)
Load the prediction utilities
from utils import predict_match_winner

# Early game prediction
result = predict_match_winner(
    early_objectives={
        'firstBlood': 1,
        'firstTower': 1,
        'firstDragon': 0,
        'firstRiftHerald': 1
    },
    model_type='early'
)

print(f"{result['winner']} will win with {result['confidence']:.1f}% confidence")
# Output: Team 1 will win with 68.5% confidence

# Mid-game prediction (more accurate)
result = predict_match_winner(
    objective_diffs={
        'tower_diff': 3,
        'dragon_diff': 1,
        'baron_diff': 1,
        'riftHerald_diff': 0
    },
    model_type='mid'
)

print(f"{result['winner']} ({result['confidence']:.1f}%)")
# Output: Team 1 (94.2%)
```

**For more examples, run:** `python demo_prediction.py= df[early_features]
y = df["winner"]

# Train your model...
```

## 📜 License

Copyright © 2026 Khalil Ayeb. All rights reserved for my original contributions. [Request written permission](https://github.com/ayebkalil/league-prediction-project/issues/new) before reusing my work unless an existing license or applicable law permits it. Earlier MIT grants remain valid for the material they cover. See the [copyright notice](LICENSE).

## 🤝 Contributing

Suggestions for improvements are welcome! Consider:
- Adding more feature engineering
- Testing advanced models (XGBoost, LightGBM)
- Implementing SHAP values for better interpretability
- Adding time-series analysis for game progression

---

**Note:** Make sure to run the EDA notebook first to generate `games_cleaned.csv` before running other notebooks.
