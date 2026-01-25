"""
Ensemble Models for League of Legends Match Prediction
Implements advanced ensemble methods for improved prediction accuracy
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import (
    VotingClassifier, 
    StackingClassifier, 
    GradientBoostingClassifier,
    RandomForestClassifier
)
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report
import joblib
import logging
from datetime import datetime
from typing import Tuple, Dict, Any

from utils import load_data, create_objective_differences, create_early_game_features
from config import *

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnsembleModelTrainer:
    """Trainer for ensemble models with comprehensive evaluation"""
    
    def __init__(self, model_type: str = 'mid'):
        """
        Initialize ensemble trainer
        
        Args:
            model_type: 'early' or 'mid' game prediction
        """
        self.model_type = model_type
        self.voting_model = None
        self.stacking_model = None
        self.best_model = None
        
    def prepare_data(self) -> Tuple[pd.DataFrame, pd.Series]:
        """Load and prepare data for modeling"""
        logger.info(f"Preparing data for {self.model_type} game model")
        df = load_data(cleaned=True)
        
        if self.model_type == 'early':
            df = create_early_game_features(df)
            features = [
                "early_objectives_won", "early_objective_score",
                "firstBlood", "firstTower", "firstDragon", 
                "firstRiftHerald", "snowball_indicator"
            ]
        elif self.model_type == 'mid':
            df = create_objective_differences(df)
            features = ['tower_diff', 'dragon_diff', 'baron_diff', 
                       'riftHerald_diff', 'total_objective_diff']
        else:
            raise ValueError("model_type must be 'early' or 'mid'")
        
        X = df[features]
        y = df[TARGET_VARIABLE]
        
        logger.info(f"Data prepared: {X.shape[0]} samples, {X.shape[1]} features")
        return X, y
    
    def create_voting_classifier(self) -> VotingClassifier:
        """
        Create voting classifier with multiple base models
        
        Returns:
            VotingClassifier with soft voting
        """
        logger.info("Creating voting classifier")
        
        estimators = [
            ('lr', Pipeline([
                ('scaler', StandardScaler()),
                ('model', LogisticRegression(C=1, max_iter=1000, random_state=RANDOM_STATE))
            ])),
            ('rf', RandomForestClassifier(
                n_estimators=200, 
                max_depth=10, 
                min_samples_split=5,
                random_state=RANDOM_STATE,
                n_jobs=-1
            )),
            ('gb', GradientBoostingClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=RANDOM_STATE
            ))
        ]
        
        voting_clf = VotingClassifier(
            estimators=estimators,
            voting='soft',
            n_jobs=-1
        )
        
        return voting_clf
    
    def create_stacking_classifier(self) -> StackingClassifier:
        """
        Create stacking classifier with meta-learner
        
        Returns:
            StackingClassifier
        """
        logger.info("Creating stacking classifier")
        
        estimators = [
            ('lr', Pipeline([
                ('scaler', StandardScaler()),
                ('model', LogisticRegression(C=1, max_iter=1000, random_state=RANDOM_STATE))
            ])),
            ('rf', RandomForestClassifier(
                n_estimators=200, 
                max_depth=10,
                random_state=RANDOM_STATE,
                n_jobs=-1
            )),
            ('gb', GradientBoostingClassifier(
                n_estimators=100,
                max_depth=5,
                random_state=RANDOM_STATE
            ))
        ]
        
        stacking_clf = StackingClassifier(
            estimators=estimators,
            final_estimator=LogisticRegression(random_state=RANDOM_STATE),
            cv=5,
            n_jobs=-1
        )
        
        return stacking_clf
    
    def evaluate_model(self, model, X_train, X_test, y_train, y_test, 
                      model_name: str) -> Dict[str, float]:
        """
        Comprehensive model evaluation
        
        Args:
            model: Trained model
            X_train, X_test, y_train, y_test: Train/test splits
            model_name: Name for display
            
        Returns:
            Dict with performance metrics
        """
        logger.info(f"Evaluating {model_name}")
        
        # Predictions
        y_pred = model.predict(X_test)
        y_proba = model.predict_proba(X_test)[:, 1]
        
        # Metrics
        accuracy = accuracy_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_proba)
        
        # Cross-validation
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
        cv_scores = cross_val_score(model, X_train, y_train, cv=cv, 
                                    scoring='roc_auc', n_jobs=-1)
        
        metrics = {
            'accuracy': accuracy,
            'roc_auc': roc_auc,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std()
        }
        
        logger.info(f"{model_name} - Accuracy: {accuracy:.4f}, ROC-AUC: {roc_auc:.4f}")
        logger.info(f"{model_name} - CV ROC-AUC: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
        
        return metrics
    
    def train_and_compare(self) -> Dict[str, Any]:
        """
        Train all ensemble models and compare performance
        
        Returns:
            Dict with best model and all metrics
        """
        logger.info("="*70)
        logger.info(f"Training Ensemble Models for {self.model_type.upper()} game prediction")
        logger.info("="*70)
        
        # Prepare data
        X, y = self.prepare_data()
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
        )
        
        results = {}
        
        # Train Voting Classifier
        print("\n🗳️  Training Voting Classifier...")
        self.voting_model = self.create_voting_classifier()
        self.voting_model.fit(X_train, y_train)
        results['voting'] = self.evaluate_model(
            self.voting_model, X_train, X_test, y_train, y_test, 
            "Voting Classifier"
        )
        
        # Train Stacking Classifier
        print("\n📚 Training Stacking Classifier...")
        self.stacking_model = self.create_stacking_classifier()
        self.stacking_model.fit(X_train, y_train)
        results['stacking'] = self.evaluate_model(
            self.stacking_model, X_train, X_test, y_train, y_test,
            "Stacking Classifier"
        )
        
        # Determine best model
        best_name = max(results, key=lambda k: results[k]['roc_auc'])
        self.best_model = self.voting_model if best_name == 'voting' else self.stacking_model
        
        print("\n" + "="*70)
        print("📊 ENSEMBLE MODELS COMPARISON")
        print("="*70)
        for name, metrics in results.items():
            print(f"\n{name.upper()}:")
            print(f"  Accuracy: {metrics['accuracy']:.4f}")
            print(f"  ROC-AUC:  {metrics['roc_auc']:.4f}")
            print(f"  CV Score: {metrics['cv_mean']:.4f} ± {metrics['cv_std']:.4f}")
        
        print(f"\n🏆 Best Model: {best_name.upper()}")
        print("="*70)
        
        # Save best model
        model_path = f"models/ensemble_{self.model_type}_game.pkl"
        metadata = {
            'model_type': self.model_type,
            'ensemble_type': best_name,
            'metrics': results[best_name],
            'train_date': datetime.now().isoformat(),
            'features': list(X.columns)
        }
        
        save_obj = {'model': self.best_model, 'metadata': metadata}
        joblib.dump(save_obj, model_path)
        logger.info(f"Best model saved to: {model_path}")
        
        return {
            'best_model': self.best_model,
            'best_name': best_name,
            'results': results,
            'metadata': metadata
        }


def main():
    """Main execution function"""
    
    print("="*70)
    print("🎯 ENSEMBLE MODELS TRAINING")
    print("="*70)
    
    # Train early game ensemble
    print("\n1️⃣  Training Early Game Ensemble Models...")
    early_trainer = EnsembleModelTrainer(model_type='early')
    early_results = early_trainer.train_and_compare()
    
    # Train mid game ensemble
    print("\n\n2️⃣  Training Mid-Game Ensemble Models...")
    mid_trainer = EnsembleModelTrainer(model_type='mid')
    mid_results = mid_trainer.train_and_compare()
    
    print("\n\n" + "="*70)
    print("✅ ALL ENSEMBLE MODELS TRAINED SUCCESSFULLY!")
    print("="*70)
    print("\nSaved models:")
    print("  - models/ensemble_early_game.pkl")
    print("  - models/ensemble_mid_game.pkl")
    

if __name__ == "__main__":
    main()
