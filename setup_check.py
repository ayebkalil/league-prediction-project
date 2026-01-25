"""
Quick Setup and Validation Script for LoL Match Prediction Project
Run this after installing requirements to validate your setup.
"""

import sys
import os


def check_dependencies():
    """Check if all required packages are installed"""
    print("Checking dependencies...")
    required_packages = [
        'pandas', 'numpy', 'sklearn', 'matplotlib', 'seaborn', 'joblib'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All dependencies installed!")
        return True


def check_data_files():
    """Check if data files exist"""
    print("\nChecking data files...")
    data_files = [
        "game data/games.csv",
        "game data/champion_info.json",
        "game data/champion_info_2.json",
        "game data/summoner_spell_info.json"
    ]
    
    all_exist = True
    for file in data_files:
        if os.path.exists(file):
            size = os.path.getsize(file) / 1024  # KB
            print(f"  ✓ {file} ({size:.1f} KB)")
        else:
            print(f"  ✗ {file} - NOT FOUND")
            all_exist = False
    
    if not all_exist:
        print("\n⚠️  Some data files are missing!")
        return False
    else:
        print("\n✅ All data files present!")
        return True


def check_notebooks():
    """Check if all notebooks exist"""
    print("\nChecking notebooks...")
    notebooks = [
        "Exploratory_Data_Analysis_(EDA) (1).ipynb",
        "Model_A1_Early_Game_Winner_Prediction (1).ipynb",
        "Model_A2_Mid_Game_Winner_Prediction (1).ipynb",
        "Model_B_Explanation_&_Interpretability (1).ipynb"
    ]
    
    all_exist = True
    for nb in notebooks:
        if os.path.exists(nb):
            print(f"  ✓ {nb}")
        else:
            print(f"  ✗ {nb} - NOT FOUND")
            all_exist = False
    
    if not all_exist:
        print("\n⚠️  Some notebooks are missing!")
        return False
    else:
        print("\n✅ All notebooks found!")
        return True


def create_directories():
    """Create necessary directories"""
    print("\nCreating directories...")
    directories = ["models", "game data"]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"  ✓ Created {directory}/")
        else:
            print(f"  ✓ {directory}/ exists")
    
    print("\n✅ Directories ready!")


def print_next_steps():
    """Print instructions for next steps"""
    print("\n" + "="*60)
    print("🚀 SETUP COMPLETE - NEXT STEPS")
    print("="*60)
    print("\n1. Run notebooks in this order:")
    print("   a) Exploratory_Data_Analysis_(EDA) (1).ipynb")
    print("      → Generates games_cleaned.csv")
    print("   b) Model_A1_Early_Game_Winner_Prediction (1).ipynb")
    print("      → Trains early-game model")
    print("   c) Model_A2_Mid_Game_Winner_Prediction (1).ipynb")
    print("      → Trains mid-game models")
    print("   d) Model_B_Explanation_&_Interpretability (1).ipynb")
    print("      → Analyzes feature importance")
    print("\n2. Check for the counter-intuitive coefficient issue:")
    print("   - Look at tower_diff coefficient in Model B")
    print("   - Should be positive but currently shows negative")
    print("   - Investigate target variable encoding")
    print("\n3. Models will be saved to models/ directory")
    print("\n4. Read PROJECT_ISSUES.md for detailed improvement suggestions")
    print("\n" + "="*60)


def main():
    """Run all validation checks"""
    print("="*60)
    print("LoL Match Prediction Project - Setup Validator")
    print("="*60)
    
    deps_ok = check_dependencies()
    data_ok = check_data_files()
    nb_ok = check_notebooks()
    
    if deps_ok and data_ok and nb_ok:
        create_directories()
        print_next_steps()
        print("\n✅ Your project is ready to run!")
        return 0
    else:
        print("\n❌ Setup incomplete - please fix the issues above")
        return 1


if __name__ == "__main__":
    sys.exit(main())
