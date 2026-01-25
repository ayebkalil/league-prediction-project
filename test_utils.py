"""
Unit Tests for League of Legends Match Prediction Utility Functions
Run with: pytest test_utils.py -v
"""

import pytest
import pandas as pd
import numpy as np
import os
import sys
from unittest.mock import patch, MagicMock

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import (
    create_objective_differences,
    create_early_game_features,
    check_data_quality
)


class TestObjectiveDifferences:
    """Test objective difference calculations"""
    
    def test_basic_calculation(self):
        """Test basic difference calculation"""
        df = pd.DataFrame({
            't1_towerKills': [5, 3, 7],
            't2_towerKills': [3, 5, 2],
            't1_dragonKills': [2, 1, 3],
            't2_dragonKills': [1, 2, 1],
            't1_baronKills': [1, 0, 2],
            't2_baronKills': [0, 1, 0],
            't1_riftHeraldKills': [1, 0, 1],
            't2_riftHeraldKills': [0, 1, 0]
        })
        
        result = create_objective_differences(df)
        
        # Check tower difference
        assert result['tower_diff'].iloc[0] == 2
        assert result['tower_diff'].iloc[1] == -2
        assert result['tower_diff'].iloc[2] == 5
        
        # Check dragon difference
        assert result['dragon_diff'].iloc[0] == 1
        assert result['dragon_diff'].iloc[1] == -1
        
        # Check total (2 + 1 + 1 + 1 = 5)
        assert result['total_objective_diff'].iloc[0] == 5
    
    def test_missing_columns(self):
        """Test error handling for missing columns"""
        df = pd.DataFrame({
            't1_towerKills': [5],
            't2_towerKills': [3]
        })
        
        with pytest.raises(ValueError, match="Missing required columns"):
            create_objective_differences(df)
    
    def test_zero_differences(self):
        """Test equal objectives (zero differences)"""
        df = pd.DataFrame({
            't1_towerKills': [5],
            't2_towerKills': [5],
            't1_dragonKills': [2],
            't2_dragonKills': [2],
            't1_baronKills': [1],
            't2_baronKills': [1],
            't1_riftHeraldKills': [1],
            't2_riftHeraldKills': [1]
        })
        
        result = create_objective_differences(df)
        
        assert result['tower_diff'].iloc[0] == 0
        assert result['dragon_diff'].iloc[0] == 0
        assert result['total_objective_diff'].iloc[0] == 0
    
    def test_negative_differences(self):
        """Test negative differences (Team 2 advantage)"""
        df = pd.DataFrame({
            't1_towerKills': [2],
            't2_towerKills': [7],
            't1_dragonKills': [1],
            't2_dragonKills': [3],
            't1_baronKills': [0],
            't2_baronKills': [2],
            't1_riftHeraldKills': [0],
            't2_riftHeraldKills': [1]
        })
        
        result = create_objective_differences(df)
        
        assert result['tower_diff'].iloc[0] == -5
        assert result['dragon_diff'].iloc[0] == -2
        assert result['total_objective_diff'].iloc[0] == -10


class TestEarlyGameFeatures:
    """Test early game feature engineering"""
    
    def test_feature_creation(self):
        """Test creation of all features"""
        df = pd.DataFrame({
            'firstBlood': [1, 0, 1],
            'firstTower': [1, 1, 0],
            'firstDragon': [1, 0, 1],
            'firstRiftHerald': [0, 1, 1]
        })
        
        result = create_early_game_features(df)
        
        # Check new columns exist
        assert 'early_objectives_won' in result.columns
        assert 'early_objective_score' in result.columns
        assert 'snowball_indicator' in result.columns
    
    def test_objective_counting(self):
        """Test counting of objectives won"""
        df = pd.DataFrame({
            'firstBlood': [1],
            'firstTower': [1],
            'firstDragon': [1],
            'firstRiftHerald': [1]
        })
        
        result = create_early_game_features(df)
        
        assert result['early_objectives_won'].iloc[0] == 4
    
    def test_snowball_indicator(self):
        """Test snowball indicator logic"""
        # 3+ objectives = snowball
        df1 = pd.DataFrame({
            'firstBlood': [1],
            'firstTower': [1],
            'firstDragon': [1],
            'firstRiftHerald': [0]
        })
        result1 = create_early_game_features(df1)
        assert result1['snowball_indicator'].iloc[0] == 1
        
        # <3 objectives = no snowball
        df2 = pd.DataFrame({
            'firstBlood': [1],
            'firstTower': [1],
            'firstDragon': [0],
            'firstRiftHerald': [0]
        })
        result2 = create_early_game_features(df2)
        assert result2['snowball_indicator'].iloc[0] == 0
    
    def test_weighted_score(self):
        """Test weighted objective scoring"""
        df = pd.DataFrame({
            'firstBlood': [1],      # Weight: 1.0
            'firstTower': [1],      # Weight: 1.5
            'firstDragon': [1],     # Weight: 2.0
            'firstRiftHerald': [1]  # Weight: 1.5
        })
        
        result = create_early_game_features(df)
        expected_score = 1.0 + 1.5 + 2.0 + 1.5  # = 6.0
        
        assert result['early_objective_score'].iloc[0] == expected_score
    
    def test_missing_columns(self):
        """Test error handling for missing columns"""
        df = pd.DataFrame({
            'firstBlood': [1],
            'firstTower': [1]
        })
        
        with pytest.raises(ValueError, match="Missing required columns"):
            create_early_game_features(df)
    
    def test_binary_values(self):
        """Test with all zeros and all ones"""
        # All zeros
        df_zeros = pd.DataFrame({
            'firstBlood': [0],
            'firstTower': [0],
            'firstDragon': [0],
            'firstRiftHerald': [0]
        })
        result_zeros = create_early_game_features(df_zeros)
        assert result_zeros['early_objectives_won'].iloc[0] == 0
        assert result_zeros['early_objective_score'].iloc[0] == 0.0
        
        # All ones
        df_ones = pd.DataFrame({
            'firstBlood': [1],
            'firstTower': [1],
            'firstDragon': [1],
            'firstRiftHerald': [1]
        })
        result_ones = create_early_game_features(df_ones)
        assert result_ones['early_objectives_won'].iloc[0] == 4


class TestDataQuality:
    """Test data quality checking"""
    
    def test_clean_data(self):
        """Test quality check on clean data"""
        df = pd.DataFrame({
            'col1': [1, 2, 3, 4, 5],
            'col2': ['a', 'b', 'c', 'd', 'e'],
            'col3': [1.1, 2.2, 3.3, 4.4, 5.5]
        })
        
        report = check_data_quality(df)
        
        assert report['shape'] == (5, 3)
        assert report['missing_values'] == 0
        assert report['duplicates'] == 0
    
    def test_missing_values(self):
        """Test detection of missing values"""
        df = pd.DataFrame({
            'col1': [1, 2, None, 4, 5],
            'col2': ['a', None, 'c', 'd', 'e']
        })
        
        report = check_data_quality(df)
        
        assert report['missing_values'] == 2
    
    def test_duplicates(self):
        """Test detection of duplicate rows"""
        df = pd.DataFrame({
            'col1': [1, 2, 3, 1, 2],
            'col2': ['a', 'b', 'c', 'a', 'b']
        })
        
        report = check_data_quality(df)
        
        assert report['duplicates'] == 2


class TestInputValidation:
    """Test input validation in predict functions"""
    
    def test_early_objectives_validation(self):
        """Test validation of early objectives input"""
        from utils import predict_match_winner
        
        # Missing keys
        with pytest.raises(ValueError, match="Missing required keys"):
            predict_match_winner(
                early_objectives={'firstBlood': 1, 'firstTower': 1},
                model_type='early'
            )
        
        # Invalid values (not 0 or 1)
        with pytest.raises(ValueError, match="must be 0 or 1"):
            predict_match_winner(
                early_objectives={
                    'firstBlood': 2,
                    'firstTower': 1,
                    'firstDragon': 1,
                    'firstRiftHerald': 1
                },
                model_type='early'
            )
    
    def test_objective_diffs_validation(self):
        """Test validation of objective differences input"""
        from utils import predict_match_winner
        
        # Missing keys
        with pytest.raises(ValueError, match="Missing required keys"):
            predict_match_winner(
                objective_diffs={'tower_diff': 3},
                model_type='mid'
            )
        
        # Invalid value types
        with pytest.raises(ValueError, match="must be numeric"):
            predict_match_winner(
                objective_diffs={
                    'tower_diff': 'three',
                    'dragon_diff': 1,
                    'baron_diff': 1,
                    'riftHerald_diff': 0
                },
                model_type='mid'
            )


# Fixtures
@pytest.fixture
def sample_game_data():
    """Sample game data for testing"""
    return pd.DataFrame({
        't1_towerKills': [5, 3, 7, 2],
        't2_towerKills': [3, 5, 2, 8],
        't1_dragonKills': [2, 1, 3, 0],
        't2_dragonKills': [1, 2, 1, 3],
        't1_baronKills': [1, 0, 2, 0],
        't2_baronKills': [0, 1, 0, 1],
        't1_riftHeraldKills': [1, 0, 1, 0],
        't2_riftHeraldKills': [0, 1, 0, 1],
        'firstBlood': [1, 0, 1, 0],
        'firstTower': [1, 1, 0, 0],
        'firstDragon': [1, 0, 1, 0],
        'firstRiftHerald': [0, 1, 1, 0],
        'winner': [1, 0, 1, 0]
    })


@pytest.fixture
def sample_early_objectives():
    """Sample early objectives for prediction"""
    return {
        'firstBlood': 1,
        'firstTower': 1,
        'firstDragon': 1,
        'firstRiftHerald': 0
    }


@pytest.fixture
def sample_objective_diffs():
    """Sample objective differences for prediction"""
    return {
        'tower_diff': 3,
        'dragon_diff': 1,
        'baron_diff': 1,
        'riftHerald_diff': 0
    }


# Performance tests
class TestPerformance:
    """Test performance with larger datasets"""
    
    def test_large_dataset_objectives(self):
        """Test objective differences with large dataset"""
        n_samples = 10000
        df = pd.DataFrame({
            't1_towerKills': np.random.randint(0, 12, n_samples),
            't2_towerKills': np.random.randint(0, 12, n_samples),
            't1_dragonKills': np.random.randint(0, 5, n_samples),
            't2_dragonKills': np.random.randint(0, 5, n_samples),
            't1_baronKills': np.random.randint(0, 3, n_samples),
            't2_baronKills': np.random.randint(0, 3, n_samples),
            't1_riftHeraldKills': np.random.randint(0, 2, n_samples),
            't2_riftHeraldKills': np.random.randint(0, 2, n_samples)
        })
        
        result = create_objective_differences(df)
        
        assert len(result) == n_samples
        assert 'tower_diff' in result.columns
        assert 'total_objective_diff' in result.columns


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
