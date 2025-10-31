#!/usr/bin/env python3
"""
Quick script to run SHAP model interpretability test
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from test_model_shap import main

if __name__ == "__main__":
    print("Running SHAP Model Interpretability Test...")
    print("=" * 50)
    
    success = main()
    
    if success:
        print("\nSHAP test completed successfully!")
        print("Check the shap_plots/ directory for visualizations")
        sys.exit(0)
    else:
        print("\nSHAP test failed!")
        sys.exit(1)