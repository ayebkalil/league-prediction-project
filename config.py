"""
Configuration file for League of Legends Match Prediction Project
"""

import os

# Project paths
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_ROOT, "game data")
MODELS_DIR = os.path.join(PROJECT_ROOT, "models")

# Data files
RAW_DATA_PATH = os.path.join(DATA_DIR, "games.csv")
CLEANED_DATA_PATH = os.path.join(DATA_DIR, "games_cleaned.csv")
CHAMPION_INFO_PATH = os.path.join(DATA_DIR, "champion_info.json")
CHAMPION_INFO_2_PATH = os.path.join(DATA_DIR, "champion_info_2.json")
SUMMONER_SPELL_PATH = os.path.join(DATA_DIR, "summoner_spell_info.json")

# Model paths
# Ensembles are the current primaries
EARLY_GAME_MODEL_PATH = os.path.join(MODELS_DIR, "ensemble_early_game.pkl")
MID_GAME_RF_PATH = os.path.join(MODELS_DIR, "ensemble_mid_game.pkl")

# Legacy/alternate models (kept for compatibility)
MID_GAME_LOGREG_PATH = os.path.join(MODELS_DIR, "mid_game_logreg.pkl")
INTERPRETABILITY_LOGREG_PATH = os.path.join(MODELS_DIR, "interpretability_logreg.pkl")
INTERPRETABILITY_RF_PATH = os.path.join(MODELS_DIR, "interpretability_rf.pkl")

# Feature groups
EARLY_GAME_FEATURES = [
    "firstBlood",
    "firstTower",
    "firstDragon",
    "firstRiftHerald"
]

T1_OBJECTIVE_FEATURES = [
    "t1_towerKills",
    "t1_dragonKills",
    "t1_baronKills",
    "t1_riftHeraldKills"
]

T2_OBJECTIVE_FEATURES = [
    "t2_towerKills",
    "t2_dragonKills",
    "t2_baronKills",
    "t2_riftHeraldKills"
]

# Model parameters
TARGET_VARIABLE = "winner"
TEST_SIZE = 0.2
RANDOM_STATE = 42
CV_FOLDS = 5

# Hyperparameter grids
LOGREG_PARAM_GRID = {
    "model__C": [0.01, 0.1, 1, 10]
}

RF_PARAM_GRID = {
    "model__n_estimators": [100, 200],
    "model__max_depth": [None, 5, 10],
    "model__min_samples_split": [2, 5]
}

# Create directories if they don't exist
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)
