# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Validate Setup
```bash
python setup_check.py
```

### Step 3: Run Notebooks in Order

#### 1️⃣ EDA Notebook (Required First)
**File:** `Exploratory_Data_Analysis_(EDA) (1).ipynb`

**What it does:**
- Loads raw game data
- Removes duplicates
- Analyzes features and correlations
- **Generates `games_cleaned.csv`**

**Time:** ~2-3 minutes

---

#### 2️⃣ Early Game Model (Optional)
**File:** `Model_A1_Early_Game_Winner_Prediction (1).ipynb`

**What it does:**
- Predicts winners using first objectives (blood, tower, dragon, herald)
- Trains Logistic Regression model
- Saves to `models/early_game_model.pkl`

**Performance:** ~65-70% accuracy (early signals are noisy)

**Time:** ~3-5 minutes

---

#### 3️⃣ Mid-Game Model (Recommended)
**File:** `Model_A2_Mid_Game_Winner_Prediction (1).ipynb`

**What it does:**
- Predicts winners using objective differences (towers, dragons, barons)
- Trains both Logistic Regression and Random Forest
- Saves to `models/mid_game_logreg.pkl` and `models/mid_game_rf.pkl`

**Performance:** ~85-95% accuracy (very reliable)

**Time:** ~5-10 minutes

---

#### 4️⃣ Interpretability Model (Optional)
**File:** `Model_B_Explanation_&_Interpretability (1).ipynb`

**What it does:**
- Explains feature importance
- Visualizes coefficient impacts
- Helps understand which objectives matter most

**Time:** ~3-5 minutes

---

### Step 4: Try the Demo
```bash
python demo_prediction.py
```

This shows how to use the trained models for predictions!

---

## 📊 New Visualizations Added

### In All Model Notebooks:
- ✅ **ROC Curves** - Model discrimination ability
- ✅ **Confusion Matrices** - True/false positives/negatives
- ✅ **Feature Importance** - Which features drive predictions
- ✅ **Learning Curves** - Training vs validation performance
- ✅ **Cross-Validation** - Stability across folds

### In EDA Notebook:
- ✅ **Data Quality Report** - Automated validation
- ✅ **Win Rate Analysis** - Per objective success rates
- ✅ **Objective Distributions** - By winner comparison
- ✅ **Advantage Analysis** - Team differences visualization

---

## 🎯 What's Been Improved

### Code Quality:
- ✅ Error handling with helpful messages
- ✅ Model persistence (save/load)
- ✅ Configuration management
- ✅ Reusable utility functions
- ✅ Type hints and docstrings

### Visualizations:
- ✅ Professional plots with proper styling
- ✅ Comprehensive model evaluation
- ✅ Feature importance rankings
- ✅ Performance comparisons

### Documentation:
- ✅ README with full instructions
- ✅ Quick start guide (this file)
- ✅ Demo script with examples
- ✅ Inline comments in notebooks

---

## 💡 Usage Examples

### Example 1: Early Game Prediction
```python
from utils import predict_match_winner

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
```

### Example 2: Mid-Game Prediction
```python
result = predict_match_winner(
    objective_diffs={
        'tower_diff': 3,      # Team 1 has 3 more towers
        'dragon_diff': 1,     # Team 1 has 1 more dragon
        'baron_diff': 1,      # Team 1 has 1 more baron
        'riftHerald_diff': 0  # Equal
    },
    model_type='mid'
)

print(f"{result['winner']} ({result['confidence']:.1f}%)")
```

### Example 3: Load and Use Model Directly
```python
from utils import load_model
import pandas as pd

model = load_model('models/mid_game_rf.pkl')

X = pd.DataFrame([{
    'tower_diff': 2,
    'dragon_diff': 1,
    'baron_diff': 0,
    'riftHerald_diff': 1,
    'total_objective_diff': 4
}])

prediction = model.predict(X)[0]
probability = model.predict_proba(X)[0]

print(f"Team {'1' if prediction else '2'} wins ({probability[prediction]*100:.1f}%)")
```

---

## 🔍 Troubleshooting

### "games_cleaned.csv not found"
**Solution:** Run the EDA notebook first - it creates this file

### "Model file not found"
**Solution:** Run the corresponding model notebook to train and save the model

### "ModuleNotFoundError"
**Solution:** Run `pip install -r requirements.txt`

### Poor model performance
**Solution:** Check if data is balanced, review feature engineering, try different hyperparameters

---

## 📈 Expected Results

| Model | Accuracy | ROC-AUC | Notes |
|-------|----------|---------|-------|
| Early Game | 65-70% | 0.70-0.75 | Noisy signals |
| Mid-Game LR | 85-90% | 0.90-0.95 | Linear relationships |
| Mid-Game RF | 90-95% | 0.95-0.98 | Best performer |

---

## 🎓 Learning Resources

### Understanding Metrics:
- **Accuracy:** Overall correctness (TP+TN)/(Total)
- **ROC-AUC:** Ability to discriminate classes (0.5=random, 1.0=perfect)
- **Precision:** When predicting win, how often correct
- **Recall:** Of all actual wins, how many caught

### Feature Engineering:
- **Difference features:** More informative than raw counts
- **Early objectives:** Binary indicators of advantage
- **Snowball effect:** Multiple early wins = higher chance

---

## 🔧 Advanced Usage

### Custom Feature Engineering:
Edit [config.py](config.py) to modify feature lists

### Hyperparameter Tuning:
Edit parameter grids in [config.py](config.py)

### Add New Models:
Use [utils.py](utils.py) helper functions for consistency

### Export Predictions:
```python
from utils import load_data, load_model
import pandas as pd

df = load_data(cleaned=True)
model = load_model('models/mid_game_rf.pkl')

# Prepare features...
predictions = model.predict(X)
df['predicted_winner'] = predictions
df.to_csv('predictions.csv', index=False)
```

---

## 🤝 Contributing

Have improvements? Consider:
- Adding new features
- Testing different algorithms
- Improving visualizations
- Adding SHAP values
- Creating web interface

---

## ✅ Checklist

- [ ] Installed dependencies
- [ ] Ran setup validation
- [ ] Executed EDA notebook
- [ ] Trained at least one model
- [ ] Tried demo script
- [ ] Made predictions
- [ ] Reviewed visualizations

---

**You're all set! Happy modeling! 🎮📊**
