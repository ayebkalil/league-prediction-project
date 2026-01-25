"""
SHAP (SHapley Additive exPlanations) Analysis
Advanced model interpretability using SHAP values
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib
import logging
from typing import Optional, Tuple

from utils import load_data, create_objective_differences, create_early_game_features
from config import *

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SHAPAnalyzer:
    """SHAP analysis for model interpretability"""
    
    def __init__(self, model_type: str = 'mid'):
        """
        Initialize SHAP analyzer
        
        Args:
            model_type: 'early' or 'mid' game prediction
        """
        self.model_type = model_type
        self.model = None
        self.explainer = None
        self.shap_values = None
        self.X_test = None
        self.feature_names = None
        
    def load_or_train_model(self) -> RandomForestClassifier:
        """Load existing model or train new one"""
        logger.info(f"Loading/training {self.model_type} game model")
        
        # Load data
        df = load_data(cleaned=True)
        
        if self.model_type == 'early':
            df = create_early_game_features(df)
            features = [
                "early_objectives_won", "early_objective_score",
                "firstBlood", "firstTower", "firstDragon", 
                "firstRiftHerald", "snowball_indicator"
            ]
        else:  # mid
            df = create_objective_differences(df)
            features = ['tower_diff', 'dragon_diff', 'baron_diff', 
                       'riftHerald_diff', 'total_objective_diff']
        
        X = df[features]
        y = df[TARGET_VARIABLE]
        self.feature_names = features
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
        )
        
        self.X_test = X_test
        
        # Try to load existing model
        model_path = f"models/{self.model_type}_game_rf.pkl"
        try:
            logger.info(f"Attempting to load model from {model_path}")
            loaded = joblib.load(model_path)
            self.model = loaded['model'] if isinstance(loaded, dict) else loaded
            logger.info("Model loaded successfully")
        except (FileNotFoundError, KeyError):
            logger.info("Model not found, training new Random Forest")
            self.model = RandomForestClassifier(
                n_estimators=200,
                max_depth=10,
                min_samples_split=5,
                random_state=RANDOM_STATE,
                n_jobs=-1
            )
            self.model.fit(X_train, y_train)
            joblib.dump(self.model, model_path)
            logger.info(f"Model trained and saved to {model_path}")
        
        return self.model
    
    def compute_shap_values(self, max_samples: int = 1000) -> np.ndarray:
        """
        Compute SHAP values for the model
        
        Args:
            max_samples: Maximum samples to use (for speed)
            
        Returns:
            SHAP values array
        """
        logger.info("Computing SHAP values...")
        
        if self.model is None:
            self.load_or_train_model()
        
        # Subsample for faster computation
        if len(self.X_test) > max_samples:
            sample_idx = np.random.choice(len(self.X_test), max_samples, replace=False)
            X_sample = self.X_test.iloc[sample_idx]
        else:
            X_sample = self.X_test
        
        # Create explainer
        self.explainer = shap.TreeExplainer(self.model)
        self.shap_values = self.explainer.shap_values(X_sample)
        
        # For binary classification, take positive class SHAP values
        if isinstance(self.shap_values, list):
            self.shap_values = self.shap_values[1]
        
        logger.info(f"SHAP values computed for {len(X_sample)} samples")
        return self.shap_values
    
    def plot_summary(self, save_path: Optional[str] = None):
        """
        Create SHAP summary plot
        
        Args:
            save_path: Optional path to save figure
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        plt.figure(figsize=(12, 8))
        shap.summary_plot(
            self.shap_values, 
            self.X_test.iloc[:len(self.shap_values)],
            show=False
        )
        plt.title(f'SHAP Summary Plot - {self.model_type.capitalize()} Game Prediction', 
                 fontsize=14, fontweight='bold', pad=20)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Summary plot saved to {save_path}")
        
        plt.show()
    
    def plot_bar(self, save_path: Optional[str] = None):
        """
        Create SHAP bar plot (mean absolute SHAP values)
        
        Args:
            save_path: Optional path to save figure
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        plt.figure(figsize=(10, 6))
        shap.summary_plot(
            self.shap_values,
            self.X_test.iloc[:len(self.shap_values)],
            plot_type="bar",
            show=False
        )
        plt.title(f'SHAP Feature Importance - {self.model_type.capitalize()} Game', 
                 fontsize=14, fontweight='bold', pad=20)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Bar plot saved to {save_path}")
        
        plt.show()
    
    def plot_waterfall(self, sample_idx: int = 0, save_path: Optional[str] = None):
        """
        Create SHAP waterfall plot for individual prediction
        
        Args:
            sample_idx: Index of sample to explain
            save_path: Optional path to save figure
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        # Create explanation object
        sample_shap = self.shap_values[sample_idx]
        sample_features = self.X_test.iloc[sample_idx]
        
        expected_value = self.explainer.expected_value
        if isinstance(expected_value, list):
            expected_value = expected_value[1]
        
        explanation = shap.Explanation(
            values=sample_shap,
            base_values=expected_value,
            data=sample_features.values,
            feature_names=self.feature_names
        )
        
        plt.figure(figsize=(10, 6))
        shap.plots.waterfall(explanation, show=False)
        plt.title(f'SHAP Waterfall Plot - Sample {sample_idx}', 
                 fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Waterfall plot saved to {save_path}")
        
        plt.show()
    
    def plot_dependence(self, feature: str, save_path: Optional[str] = None):
        """
        Create SHAP dependence plot for a feature
        
        Args:
            feature: Feature name to plot
            save_path: Optional path to save figure
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        plt.figure(figsize=(10, 6))
        shap.dependence_plot(
            feature,
            self.shap_values,
            self.X_test.iloc[:len(self.shap_values)],
            show=False
        )
        plt.title(f'SHAP Dependence Plot - {feature}', 
                 fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Dependence plot saved to {save_path}")
        
        plt.show()
    
    def get_feature_importance(self) -> pd.DataFrame:
        """
        Get feature importance based on mean absolute SHAP values
        
        Returns:
            DataFrame with feature importance
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        importance = np.abs(self.shap_values).mean(axis=0)
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': importance
        }).sort_values('importance', ascending=False)
        
        return importance_df


def main():
    """Main execution function"""
    
    print("="*70)
    print("🔍 SHAP INTERPRETABILITY ANALYSIS")
    print("="*70)
    
    # Analyze mid-game model
    print("\n📊 Analyzing Mid-Game Model...")
    mid_analyzer = SHAPAnalyzer(model_type='mid')
    mid_analyzer.load_or_train_model()
    mid_analyzer.compute_shap_values()
    
    print("\n📈 Creating visualizations...")
    
    # Summary plot
    print("  1. SHAP Summary Plot")
    mid_analyzer.plot_summary()
    
    # Bar plot
    print("  2. SHAP Bar Plot")
    mid_analyzer.plot_bar()
    
    # Feature importance table
    print("  3. Feature Importance Table")
    importance = mid_analyzer.get_feature_importance()
    print("\n" + "="*50)
    print("FEATURE IMPORTANCE (Mean |SHAP|)")
    print("="*50)
    for _, row in importance.iterrows():
        print(f"{row['feature']:25s}: {row['importance']:.4f}")
    
    # Waterfall for first 3 samples
    print("\n  4. Sample Waterfall Plots")
    for i in range(min(3, len(mid_analyzer.X_test))):
        mid_analyzer.plot_waterfall(sample_idx=i)
    
    print("\n" + "="*70)
    print("✅ SHAP ANALYSIS COMPLETE!")
    print("="*70)


if __name__ == "__main__":
    # Check if shap is installed
    try:
        import shap
        main()
    except ImportError:
        print("="*70)
        print("⚠️  SHAP library not installed")
        print("="*70)
        print("\nTo use SHAP analysis, install with:")
        print("  pip install shap")
        print("\nNote: SHAP may take a few minutes to install and requires C++ build tools")
