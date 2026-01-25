"""
Utility functions for League of Legends Match Prediction Project
"""

import pandas as pd
import numpy as np
import joblib
import os
import logging
from typing import Dict, Optional, Union, List, Tuple
from config import *

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_data(cleaned: bool = True) -> pd.DataFrame:
    """
    Load dataset (raw or cleaned)
    
    Args:
        cleaned (bool): If True, load cleaned data; otherwise load raw data
        
    Returns:
        pd.DataFrame: Loaded dataset
        
    Raises:
        FileNotFoundError: If data file doesn't exist
        ValueError: If loaded data is empty
    """
    path = CLEANED_DATA_PATH if cleaned else RAW_DATA_PATH
    logger.info(f"Loading {'cleaned' if cleaned else 'raw'} data from: {path}")
    
    if not os.path.exists(path):
        logger.error(f"Data file not found: {path}")
        raise FileNotFoundError(
            f"Data file not found: {path}\n"
            "Please ensure data exists or run EDA notebook first."
        )
    
    df = pd.read_csv(path)
    
    if df.empty:
        logger.error("Loaded dataset is empty")
        raise ValueError("Dataset is empty")
    
    logger.info(f"Successfully loaded {len(df):,} rows and {len(df.columns)} columns")
    return df


def save_model(model, filepath: str, metadata: Optional[Dict] = None) -> None:
    """
    Save a trained model to disk with optional metadata
    
    Args:
        model: Trained scikit-learn model
        filepath (str): Path to save the model
        metadata (dict, optional): Additional metadata (accuracy, date, etc.)
    
    Raises:
        ValueError: If model is None
    """
    if model is None:
        logger.error("Cannot save None model")
        raise ValueError("Model cannot be None")
    
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Save model with metadata if provided
    save_obj = {'model': model, 'metadata': metadata} if metadata else model
    joblib.dump(save_obj, filepath)
    
    logger.info(f"Model saved to: {filepath}")
    if metadata:
        logger.info(f"Metadata: {metadata}")
    print(f"Model saved to: {filepath}")


def load_model(filepath: str) -> Union[object, Dict]:
    """
    Load a trained model from disk
    
    Args:
        filepath (str): Path to the saved model
        
    Returns:
        Trained scikit-learn model or dict with model and metadata
        
    Raises:
        FileNotFoundError: If model file doesn't exist
    """
    logger.info(f"Loading model from: {filepath}")
    
    if not os.path.exists(filepath):
        logger.error(f"Model file not found: {filepath}")
        raise FileNotFoundError(f"Model file not found: {filepath}")
    
    loaded = joblib.load(filepath)
    
    # If saved with metadata, unwrap to get the actual model
    if isinstance(loaded, dict) and 'model' in loaded:
        logger.info(f"Model loaded successfully (with metadata)")
        model = loaded['model']
    else:
        logger.info(f"Model loaded successfully")
        model = loaded
    
    print(f"Model loaded from: {filepath}")
    return model


def create_objective_differences(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create difference features between Team 1 and Team 2 objectives
    
    Args:
        df (pd.DataFrame): Input dataframe
        
    Returns:
        pd.DataFrame: Dataframe with added difference features
        
    Raises:
        ValueError: If required columns are missing
    """
    required_cols = ['t1_towerKills', 't2_towerKills', 't1_dragonKills', 't2_dragonKills',
                     't1_baronKills', 't2_baronKills', 't1_riftHeraldKills', 't2_riftHeraldKills']
    missing_cols = [col for col in required_cols if col not in df.columns]
    
    if missing_cols:
        logger.error(f"Missing required columns: {missing_cols}")
        raise ValueError(f"Missing required columns: {missing_cols}")
    
    df = df.copy()
    logger.debug("Creating objective difference features")
    
    df["tower_diff"] = df["t1_towerKills"] - df["t2_towerKills"]
    df["dragon_diff"] = df["t1_dragonKills"] - df["t2_dragonKills"]
    df["baron_diff"] = df["t1_baronKills"] - df["t2_baronKills"]
    df["riftHerald_diff"] = df["t1_riftHeraldKills"] - df["t2_riftHeraldKills"]
    
    df["total_objective_diff"] = (
        df["tower_diff"] +
        df["dragon_diff"] +
        df["baron_diff"] +
        df["riftHerald_diff"]
    )
    
    return df


def create_early_game_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create engineered features from early game indicators
    
    Args:
        df (pd.DataFrame): Input dataframe with early game features
        
    Returns:
        pd.DataFrame: Dataframe with added engineered features
        
    Raises:
        ValueError: If required columns are missing
    """
    required_cols = ['firstBlood', 'firstTower', 'firstDragon', 'firstRiftHerald']
    missing_cols = [col for col in required_cols if col not in df.columns]
    
    if missing_cols:
        logger.error(f"Missing required columns: {missing_cols}")
        raise ValueError(f"Missing required columns: {missing_cols}")
    
    df = df.copy()
    logger.debug("Creating early game features")
    
    # Count of early objectives won
    df["early_objectives_won"] = (
        df["firstBlood"] +
        df["firstTower"] +
        df["firstDragon"] +
        df["firstRiftHerald"]
    )
    
    # Weighted score (based on objective importance)
    df["early_objective_score"] = (
        1.0 * df["firstBlood"] +
        1.5 * df["firstTower"] +
        2.0 * df["firstDragon"] +
        1.5 * df["firstRiftHerald"]
    )
    
    # Snowball indicator (3+ objectives)
    df["snowball_indicator"] = (df["early_objectives_won"] >= 3).astype(int)
    
    return df


def print_model_metrics(y_true, y_pred, y_proba=None, model_name="Model"):
    """
    Print comprehensive model evaluation metrics
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        y_proba: Predicted probabilities (optional)
        model_name: Name of the model for display
    """
    from sklearn.metrics import accuracy_score, roc_auc_score, classification_report
    
    print(f"\n{'='*50}")
    print(f"{model_name} Performance")
    print(f"{'='*50}")
    print(f"Accuracy: {accuracy_score(y_true, y_pred):.4f}")
    
    if y_proba is not None:
        print(f"ROC-AUC: {roc_auc_score(y_true, y_proba):.4f}")
    
    print("\nClassification Report:")
    print(classification_report(y_true, y_pred))


def check_data_quality(df):
    """
    Perform basic data quality checks
    
    Args:
        df (pd.DataFrame): Input dataframe
        
    Returns:
        dict: Dictionary with data quality metrics
    """
    quality_report = {
        "shape": df.shape,
        "missing_values": df.isnull().sum().sum(),
        "duplicates": df.duplicated().sum(),
        "memory_usage": f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB"
    }
    
    print("\n" + "="*50)
    print("Data Quality Report")
    print("="*50)
    for key, value in quality_report.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    return quality_report


def predict_match_winner(
    early_objectives: Optional[Dict[str, int]] = None,
    objective_diffs: Optional[Dict[str, int]] = None,
    model_type: str = 'early'
) -> Dict[str, Union[str, int, float, Dict]]:
    """
    Predict match winner based on game state
    
    Args:
        early_objectives: dict with keys ['firstBlood', 'firstTower', 'firstDragon', 'firstRiftHerald']
        objective_diffs: dict with keys ['tower_diff', 'dragon_diff', 'baron_diff', 'riftHerald_diff']
        model_type: 'early' or 'mid'
        
    Returns:
        dict with prediction and probability
        
    Raises:
        ValueError: If invalid inputs or model_type
        FileNotFoundError: If model file doesn't exist
    """
    import warnings
    warnings.filterwarnings('ignore')
    
    logger.info(f"Predicting winner using {model_type} game model")
    
    if model_type == 'early':
        if early_objectives is None:
            logger.error("early_objectives required for early game prediction")
            raise ValueError("early_objectives required for early game prediction")
        
        # Validate early_objectives keys
        required_keys = ['firstBlood', 'firstTower', 'firstDragon', 'firstRiftHerald']
        missing_keys = [k for k in required_keys if k not in early_objectives]
        if missing_keys:
            logger.error(f"Missing required keys in early_objectives: {missing_keys}")
            raise ValueError(f"Missing required keys: {missing_keys}")
        
        # Validate values are binary (0 or 1)
        for key, value in early_objectives.items():
            if value not in [0, 1]:
                logger.error(f"Invalid value for {key}: {value} (must be 0 or 1)")
                raise ValueError(f"All values must be 0 or 1, got {value} for {key}")
        
        model = load_model(EARLY_GAME_MODEL_PATH)
        df_input = pd.DataFrame([early_objectives])
        df_input = create_early_game_features(df_input)
        
        features = [
            "early_objectives_won", "early_objective_score",
            "firstBlood", "firstTower", "firstDragon", "firstRiftHerald", "snowball_indicator"
        ]
        X = df_input[features]
        
    elif model_type == 'mid':
        if objective_diffs is None:
            logger.error("objective_diffs required for mid game prediction")
            raise ValueError("objective_diffs required for mid game prediction")
        
        # Validate objective_diffs keys
        required_keys = ['tower_diff', 'dragon_diff', 'baron_diff', 'riftHerald_diff']
        missing_keys = [k for k in required_keys if k not in objective_diffs]
        if missing_keys:
            logger.error(f"Missing required keys in objective_diffs: {missing_keys}")
            raise ValueError(f"Missing required keys: {missing_keys}")
        
        # Validate values are integers
        for key, value in objective_diffs.items():
            if not isinstance(value, (int, float)):
                logger.error(f"Invalid value type for {key}: {type(value)}")
                raise ValueError(f"All values must be numeric, got {type(value)} for {key}")
        
        model = load_model(MID_GAME_RF_PATH)
        df_input = pd.DataFrame([objective_diffs])
        
        features = ['tower_diff', 'dragon_diff', 'baron_diff', 'riftHerald_diff']
        if 'total_objective_diff' not in df_input.columns:
            df_input['total_objective_diff'] = df_input[features].sum(axis=1)
        
        X = df_input[features + ['total_objective_diff']]
    
    else:
        raise ValueError("model_type must be 'early' or 'mid'")
    
    probability = model.predict_proba(X)[0]
    # Predict based on highest probability (argmax)
    prediction = int(np.argmax(probability))
    
    winner = "Team 1" if prediction == 1 else "Team 2"
    confidence = probability[prediction] * 100
    
    return {
        'winner': winner,
        'prediction': prediction,
        'confidence': confidence,
        'probabilities': {
            'Team 2': probability[0] * 100,
            'Team 1': probability[1] * 100
        }
    }


def plot_feature_correlations(df, features, target='winner', figsize=(12, 10)):
    """
    Plot correlation heatmap for specified features
    
    Args:
        df: DataFrame
        features: List of feature names
        target: Target variable name
        figsize: Figure size tuple
    """
    import seaborn as sns
    import matplotlib.pyplot as plt
    
    corr_data = df[features + [target]].corr()
    
    plt.figure(figsize=figsize)
    sns.heatmap(corr_data, annot=True, fmt='.2f', cmap='coolwarm', 
                center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})
    plt.title('Feature Correlation Heatmap', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.show()
    
    return corr_data


if __name__ == "__main__":
    print("Utility functions loaded successfully!")
    print("\nAvailable functions:")
    print("- load_data()")
    print("- save_model()")
    print("- load_model()")
    print("- create_objective_differences()")
    print("- create_early_game_features()")
    print("- print_model_metrics()")
    print("- check_data_quality()")
    print("- predict_match_winner()")
    print("- plot_feature_correlations()")
