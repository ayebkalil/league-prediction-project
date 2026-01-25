"""
Demo Script - League of Legends Match Winner Prediction
Shows how to use the trained models for predictions
"""

import pandas as pd
import numpy as np
from utils import predict_match_winner, load_model, load_data
from config import *

print("="*70)
print("League of Legends Match Winner Prediction - Demo")
print("="*70)

# Example 1: Early Game Prediction
print("\n📊 EXAMPLE 1: Early Game Prediction")
print("-" * 70)

early_game_scenario = {
    'firstBlood': 1,        # Team 1 got first blood
    'firstTower': 1,        # Team 1 got first tower
    'firstDragon': 0,       # Team 2 got first dragon
    'firstRiftHerald': 1    # Team 1 got first rift herald
}

print("\nGame State:")
print(f"  First Blood:       {'✓ Team 1' if early_game_scenario['firstBlood'] else '✗ Team 2'}")
print(f"  First Tower:       {'✓ Team 1' if early_game_scenario['firstTower'] else '✗ Team 2'}")
print(f"  First Dragon:      {'✓ Team 1' if early_game_scenario['firstDragon'] else '✗ Team 2'}")
print(f"  First Rift Herald: {'✓ Team 1' if early_game_scenario['firstRiftHerald'] else '✗ Team 2'}")

try:
    result = predict_match_winner(early_objectives=early_game_scenario, model_type='early')
    print(f"\n🎯 Prediction: {result['winner']} will win")
    print(f"   Confidence: {result['confidence']:.1f}%")
    print(f"\n   Detailed Probabilities:")
    print(f"   • Team 1: {result['probabilities']['Team 1']:.1f}%")
    print(f"   • Team 2: {result['probabilities']['Team 2']:.1f}%")
except Exception as e:
    print(f"\n⚠️  Cannot make prediction: {e}")
    print("   Please train the model first by running Model_A1 notebook")

# Example 2: Mid Game Prediction
print("\n\n📊 EXAMPLE 2: Mid-Game Prediction")
print("-" * 70)

mid_game_scenario = {
    'tower_diff': 3,        # Team 1 has 3 more towers
    'dragon_diff': 1,       # Team 1 has 1 more dragon
    'baron_diff': 1,        # Team 1 has 1 more baron
    'riftHerald_diff': 0    # Equal Rift Heralds
}

print("\nObjective Advantages (Team 1 - Team 2):")
print(f"  Towers:       +{mid_game_scenario['tower_diff']}")
print(f"  Dragons:      +{mid_game_scenario['dragon_diff']}")
print(f"  Barons:       +{mid_game_scenario['baron_diff']}")
print(f"  Rift Heralds: +{mid_game_scenario['riftHerald_diff']}")
print(f"  Total Edge:   +{sum(mid_game_scenario.values())}")

try:
    result = predict_match_winner(objective_diffs=mid_game_scenario, model_type='mid')
    print(f"\n🎯 Prediction: {result['winner']} will win")
    print(f"   Confidence: {result['confidence']:.1f}%")
    print(f"\n   Detailed Probabilities:")
    print(f"   • Team 1: {result['probabilities']['Team 1']:.1f}%")
    print(f"   • Team 2: {result['probabilities']['Team 2']:.1f}%")
except Exception as e:
    print(f"\n⚠️  Cannot make prediction: {e}")
    print("   Please train the model first by running Model_A2 notebook")

# Example 3: Batch Prediction
print("\n\n📊 EXAMPLE 3: Batch Prediction from Test Data")
print("-" * 70)

try:
    df = load_data(cleaned=True)
    print(f"\nLoaded {len(df):,} matches from cleaned dataset")
    
    # Sample 5 random matches
    sample = df.sample(5, random_state=42)
    
    print("\nPredicting on 5 random matches...\n")
    
    for idx, (_, row) in enumerate(sample.iterrows(), 1):
        scenario = {
            'tower_diff': row['t1_towerKills'] - row['t2_towerKills'],
            'dragon_diff': row['t1_dragonKills'] - row['t2_dragonKills'],
            'baron_diff': row['t1_baronKills'] - row['t2_baronKills'],
            'riftHerald_diff': row['t1_riftHeraldKills'] - row['t2_riftHeraldKills']
        }
        
        try:
            result = predict_match_winner(objective_diffs=scenario, model_type='mid')
            actual_winner = "Team 1" if row['winner'] == 1 else "Team 2"
            correct = "✓" if result['winner'] == actual_winner else "✗"
            
            print(f"Match {idx}: {correct}")
            print(f"  Predicted: {result['winner']} ({result['confidence']:.1f}%)")
            print(f"  Actual:    {actual_winner}")
            print(f"  Advantages: T:{scenario['tower_diff']:+d} D:{scenario['dragon_diff']:+d} "
                  f"B:{scenario['baron_diff']:+d} RH:{scenario['riftHerald_diff']:+d}")
            print()
            
        except Exception as e:
            print(f"Match {idx}: Error - {e}\n")
            
except FileNotFoundError:
    print("\n⚠️  Cleaned dataset not found. Please run EDA notebook first.")
except Exception as e:
    print(f"\n⚠️  Error: {e}")

# Summary
print("\n" + "="*70)
print("💡 TIPS FOR USING THE MODELS")
print("="*70)
print("""
1. Early Game Model:
   - Best for predictions in first 10-15 minutes
   - Uses binary first objective indicators
   - Less accurate but gives early insights

2. Mid-Game Model:
   - Best for predictions after 15-20 minutes
   - Uses cumulative objective counts
   - Much more accurate with accumulated data

3. Model Files Location:
   - models/early_game_model.pkl
   - models/mid_game_rf.pkl (recommended)
   - models/mid_game_logreg.pkl (alternative)

4. To use in your own code:
   from utils import predict_match_winner
   
   result = predict_match_winner(
       early_objectives={'firstBlood': 1, 'firstTower': 1, ...},
       model_type='early'
   )
   print(result['winner'], result['confidence'])
""")

print("="*70)
print("Demo Complete!")
print("="*70)
