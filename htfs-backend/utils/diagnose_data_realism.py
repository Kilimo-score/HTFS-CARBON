"""
Data Realism and Model Weights Diagnostic Tool

PURPOSE:
Validates that training data has realistic patterns and that the model's learned
feature importances align with configured expectations. Identifies data quality
issues before they affect model performance.

WHAT THIS CHECKS:
1. Data Distributions
   - Target variable (default_probability) mean, variance, range
   - Feature distributions for constant values, skewness, outliers
   - Identifies unrealistic or problematic patterns

2. Feature-Target Correlations
   - Verifies features correlate with target in expected direction
   - bill_payment_consistency should negatively correlate (higher = lower default)
   - drought_risk should positively correlate (higher = higher default)
   - Flags weak correlations (< 0.05) and wrong signs

3. Model Feature Importance
   - Compares model's learned importance to configured weights
   - High-weight features (1.0) should have high model importance
   - Low-weight features (0.33) should have lower model importance
   - Flags mismatches that indicate training issues

4. Risk Category Distribution
   - Checks if VERY_LOW, LOW, MEDIUM, HIGH categories are balanced
   - Expected ranges: LOW 20-35%, MEDIUM 25-40%, etc.
   - Unbalanced data can cause biased predictions

OUTPUTS:
- Console report with detailed checks and status indicators
- diagnostic_report.json with full results
- Overall health assessment: HEALTHY, NEEDS_ATTENTION, or PROBLEMATIC

WHEN TO RUN:
- After generating new training data
- Before training a model
- When model predictions seem off
- As part of data quality pipeline

USAGE:
python utils/check_data_realism.py
"""

import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import pickle
from scipy.stats import pearsonr
from typing import Dict, Any
import warnings
warnings.filterwarnings('ignore')

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from app.config import MODEL_FILE_PATH, FEATURE_WEIGHTS


class DataRealismChecker:
    """
    Comprehensive data quality and model behavior validation.
    
    Checks training data distributions, correlations, and model feature
    importance to ensure realistic patterns and expected behavior.
    """
    
    def __init__(self):
        """Initialize checker with data file paths"""
        self.data_files = {
            'training': 'data/training_data.csv',
            'validation': 'data/validation_data.csv', 
            'test': 'data/test_data.csv'
        }
        self.all_data = None
        self.model_data = None
        
    def load_data(self) -> bool:
        """
        Load all available training data files.
        
        Returns:
            bool: True if at least one data file loaded successfully
        """
        print("Loading Training Data...")
        print("-" * 60)
        
        dataframes = []
        for name, filepath in self.data_files.items():
            if Path(filepath).exists():
                df = pd.read_csv(filepath)
                df['data_split'] = name
                dataframes.append(df)
                print(f"  {name}: {len(df)} samples")
            else:
                print(f"  {name}: File not found")
        
        if not dataframes:
            print("\nError: No data files found!")
            return False
        
        self.all_data = pd.concat(dataframes, ignore_index=True)
        print(f"\nTotal samples: {len(self.all_data)}")
        return True
    
    def load_model_info(self) -> bool:
        """
        Load trained model information.
        
        Returns:
            bool: True if model loaded successfully
        """
        print("\n" + "=" * 60)
        print("Loading Model Information...")
        print("-" * 60)
        
        if not MODEL_FILE_PATH.exists():
            print(f"Error: Model file not found at {MODEL_FILE_PATH}")
            return False
        
        try:
            with open(MODEL_FILE_PATH, 'rb') as f:
                self.model_data = pickle.load(f)
            
            print(f"Model loaded successfully")
            print(f"  Type: {self.model_data.get('model_type', 'Unknown')}")
            print(f"  Date: {self.model_data.get('training_date', 'Unknown')}")
            
            # Show training metrics if available
            metrics = self.model_data.get('training_metrics', {})
            if metrics:
                print(f"  Test Accuracy: {metrics.get('test_accuracy', 'N/A')}")
                print(f"  Test AUC: {metrics.get('test_auc', 'N/A')}")
            
            return True
            
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    
    def check_data_distributions(self) -> Dict[str, bool]:
        """
        Check if data distributions are realistic.
        
        Validates target variable and feature distributions for:
        - Reasonable mean and variance
        - Sufficient unique values
        - Acceptable skewness
        - Outlier percentage
        
        Returns:
            Dict[str, bool]: Dictionary of detected issues
        """
        print("\n" + "=" * 60)
        print("Checking Data Distributions...")
        print("-" * 60)
        
        issues = {}
        
        # ========================================
        # Check target distribution
        # ========================================
        target_stats = self.all_data['default_probability'].describe()
        print(f"\nDefault Probability Distribution:")
        print(f"  Mean: {target_stats['mean']:.3f}")
        print(f"  Std:  {target_stats['std']:.3f}")
        print(f"  Min:  {target_stats['min']:.3f}")
        print(f"  Max:  {target_stats['max']:.3f}")
        
        # Check for unrealistic target values
        if target_stats['mean'] < 0.1 or target_stats['mean'] > 0.9:
            issues['target_mean_extreme'] = True
            print(f"  Warning: Extreme mean default probability: {target_stats['mean']:.3f}")
        
        if target_stats['std'] < 0.05:
            issues['target_low_variance'] = True
            print(f"  Warning: Very low variance in default probability: {target_stats['std']:.3f}")
        
        # ========================================
        # Check feature distributions
        # ========================================
        feature_cols = [col for col in self.all_data.columns 
                       if col not in ['farmer_id', 'default_probability', 'risk_category', 'data_split']]
        
        print(f"\nFeature Distribution Analysis:")
        feature_issues_found = False
        
        for feature in feature_cols:
            feature_data = self.all_data[feature]
            
            # Check for constant values (insufficient variance)
            if feature_data.nunique() <= 2:
                issues[f'{feature}_constant'] = True
                print(f"  Warning: {feature} has too few unique values ({feature_data.nunique()})")
                feature_issues_found = True
            
            # Check for extreme skewness (asymmetric distribution)
            if abs(feature_data.skew()) > 3:
                issues[f'{feature}_skewed'] = True
                print(f"  Warning: {feature} is highly skewed (skew: {feature_data.skew():.2f})")
                feature_issues_found = True
            
            # Check for outliers (values beyond 3 standard deviations)
            z_scores = np.abs((feature_data - feature_data.mean()) / feature_data.std())
            outlier_pct = (z_scores > 3).mean() * 100
            if outlier_pct > 10:
                issues[f'{feature}_outliers'] = True
                print(f"  Warning: {feature} has high outlier percentage ({outlier_pct:.1f}%)")
                feature_issues_found = True
        
        if not feature_issues_found:
            print("  All feature distributions look reasonable")
        
        return issues
    
    def check_feature_correlations(self) -> Dict[str, float]:
        """
        Check correlations between features and target variable.
        
        Validates that features correlate with default probability in the
        expected direction (positive or negative) and with sufficient strength.
        
        Returns:
            Dict[str, float]: Feature correlation coefficients
        """
        print("\n" + "=" * 60)
        print("Checking Feature-Target Correlations...")
        print("-" * 60)
        
        feature_cols = [col for col in self.all_data.columns 
                       if col not in ['farmer_id', 'default_probability', 'risk_category', 'data_split']]
        
        correlations = {}
        
        # Expected correlation signs for each feature
        expected_signs = {
            'bill_payment_consistency': -1,  # Higher = lower default
            'farm_efficiency': -1,
            'mpesa_average_balance': -1,
            'sacco_score_institutional': -1,
            'ndvi': -1,
            'drought_risk': +1,              # Higher = higher default
            'account_age_months': -1,
            'farm_size': -1,
            'land_value': -1,
            'net_income': -1
        }
        
        print("\nFeature → Default Probability Correlation:")
        print("-" * 60)
        
        issues = []
        
        for feature in feature_cols:
            # Calculate Pearson correlation
            corr, p_value = pearsonr(self.all_data[feature], self.all_data['default_probability'])
            correlations[feature] = corr
            
            # Check if correlation sign matches expectation
            expected_sign = expected_signs.get(feature, 0)
            actual_sign = 1 if corr > 0 else -1
            
            # Determine status
            status = "OK"
            if expected_sign != 0 and (expected_sign * actual_sign < 0):
                status = "WRONG_SIGN"
                issues.append(f"{feature}: Wrong correlation sign (expected {'+' if expected_sign > 0 else '-'}, got {'+' if corr > 0 else '-'})")
            elif abs(corr) < 0.05:
                status = "WEAK"
                issues.append(f"{feature}: Very weak correlation ({corr:.3f})")
            elif expected_sign != 0 and (expected_sign * actual_sign > 0) and abs(corr) > 0.1:
                status = "GOOD"
            
            print(f"{feature:25} | {corr:+6.3f} | p={p_value:.3f} | {status}")
        
        if issues:
            print(f"\nCorrelation Issues Detected:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print(f"\nAll correlations look reasonable")
        
        return correlations
    
    def check_model_feature_importance(self) -> Dict[str, float]:
        """
        Check model's learned feature importance vs configured weights.
        
        Validates that high-weight features in config have high importance
        in the trained model, and vice versa.
        
        Returns:
            Dict[str, float]: Normalized model feature importance scores
        """
        print("\n" + "=" * 60)
        print("Checking Model Feature Importance...")
        print("-" * 60)
        
        if not self.model_data:
            print("Error: No model data available")
            return {}
        
        model_importance = self.model_data.get('feature_importances', {})
        
        if not model_importance:
            print("Error: No feature importance data in model")
            return {}
        
        print("\nFeature Importance: Model vs Config:")
        print("-" * 60)
        
        # Normalize model importance to 0-1 scale for comparison
        max_importance = max(model_importance.values()) if model_importance else 1
        normalized_importance = {k: v/max_importance for k, v in model_importance.items()}
        
        issues = []
        
        for feature in FEATURE_WEIGHTS.keys():
            config_weight = FEATURE_WEIGHTS[feature]
            model_weight = normalized_importance.get(feature, 0.0)
            
            # Determine weight category
            if config_weight == 1.0:
                category = "HIGH"
            elif config_weight >= 0.6:
                category = "MED"
            else:
                category = "LOW"
            
            # Check for mismatches between config and model
            status = "OK"
            if config_weight == 1.0 and model_weight < 0.3:
                status = "MISMATCH"
                issues.append(f"{feature}: High config weight but low model importance")
            elif config_weight < 0.5 and model_weight > 0.7:
                status = "UNEXPECTED"
                issues.append(f"{feature}: Low config weight but high model importance")
            
            print(f"{feature:25} | Config: {config_weight:.2f} | Model: {model_weight:.3f} | {category} | {status}")
        
        if issues:
            print(f"\nWeight Mismatch Issues:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print(f"\nModel importance matches config weights")
        
        return normalized_importance
    
    def check_risk_category_distribution(self) -> Dict[str, int]:
        """
        Check distribution of risk categories in the data.
        
        Validates that risk categories are reasonably balanced and within
        expected ranges to prevent biased model predictions.
        
        Returns:
            Dict[str, int]: Count of samples in each risk category
        """
        print("\n" + "=" * 60)
        print("Checking Risk Category Distribution...")
        print("-" * 60)
        
        risk_dist = self.all_data['risk_category'].value_counts()
        total = len(self.all_data)
        
        print("\nRisk Category Distribution:")
        print("-" * 60)
        
        # Expected percentage ranges for each category
        expected_ranges = {
            'VERY_LOW_RISK': (0.10, 0.25),  # 10-25%
            'LOW_RISK': (0.20, 0.35),       # 20-35%
            'MEDIUM_RISK': (0.25, 0.40),    # 25-40%
            'HIGH_RISK': (0.05, 0.20)       # 5-20%
        }
        
        issues = []
        
        for category in ['VERY_LOW_RISK', 'LOW_RISK', 'MEDIUM_RISK', 'HIGH_RISK']:
            count = risk_dist.get(category, 0)
            percentage = count / total
            
            expected_min, expected_max = expected_ranges.get(category, (0, 1))
            
            # Determine status
            status = "OK"
            if percentage == 0:
                status = "MISSING"
            elif not (expected_min <= percentage <= expected_max):
                status = "OUT_OF_RANGE"
                issues.append(f"{category}: {percentage:.1%} (expected {expected_min:.0%}-{expected_max:.0%})")
            
            print(f"{category:15} | {count:4d} ({percentage:5.1%}) | {status}")
        
        if issues:
            print(f"\nDistribution Issues:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print(f"\nRisk distribution looks balanced")
        
        return dict(risk_dist)
    
    def generate_diagnostic_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive diagnostic report.
        
        Runs all validation checks and produces an overall health assessment
        of the training data and model.
        
        Returns:
            Dict[str, Any]: Complete diagnostic report with all check results
        """
        print("=" * 60)
        print("COMPREHENSIVE DATA REALISM DIAGNOSTIC")
        print("=" * 60)
        
        report = {
            'data_loaded': False,
            'model_loaded': False,
            'distribution_issues': {},
            'correlations': {},
            'importance_mismatch': {},
            'risk_distribution': {},
            'overall_health': 'UNKNOWN'
        }
        
        # ========================================
        # Load data and model
        # ========================================
        report['data_loaded'] = self.load_data()
        if not report['data_loaded']:
            report['overall_health'] = 'CRITICAL'
            return report
        
        report['model_loaded'] = self.load_model_info()
        
        # ========================================
        # Run all diagnostic checks
        # ========================================
        report['distribution_issues'] = self.check_data_distributions()
        report['correlations'] = self.check_feature_correlations()
        report['risk_distribution'] = self.check_risk_category_distribution()
        
        if report['model_loaded']:
            report['importance_mismatch'] = self.check_model_feature_importance()
        
        # ========================================
        # Determine overall health status
        # ========================================
        issue_count = len([v for v in report['distribution_issues'].values() if v])
        weak_correlations = len([c for c in report['correlations'].values() if abs(c) < 0.1])
        
        if issue_count == 0 and weak_correlations <= 2:
            report['overall_health'] = 'HEALTHY'
        elif issue_count <= 3 and weak_correlations <= 5:
            report['overall_health'] = 'NEEDS_ATTENTION'
        else:
            report['overall_health'] = 'PROBLEMATIC'
        
        # ========================================
        # Final summary
        # ========================================
        print(f"\n" + "=" * 60)
        print(f"OVERALL DATA HEALTH: {report['overall_health']}")
        print("=" * 60)
        
        if report['overall_health'] == 'HEALTHY':
            print("Data and model look good")
        elif report['overall_health'] == 'NEEDS_ATTENTION':
            print("Some issues found, but manageable")
        else:
            print("Significant issues detected - recommend data regeneration")
        
        print(f"\nRecommendations:")
        if issue_count > 0:
            print("  1. Regenerate training data with better correlations")
        if weak_correlations > 3:
            print("  2. Adjust feature weight calculations in data generation")
        if not report['model_loaded']:
            print("  3. Train a new model")
        
        return report


def main():
    """Run comprehensive diagnostic and save report"""
    checker = DataRealismChecker()
    report = checker.generate_diagnostic_report()
    
    # ========================================
    # Save report to JSON file
    # ========================================
    import json
    
    # Convert numpy types to regular Python types for JSON serialization
    def convert_numpy_types(obj):
        if isinstance(obj, dict):
            return {k: convert_numpy_types(v) for k, v in obj.items()}
        elif isinstance(obj, (np.integer, np.int64)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64, np.float32)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        else:
            return obj
    
    json_report = convert_numpy_types(report)
    
    with open('diagnostic_report.json', 'w') as f:
        json.dump(json_report, f, indent=2)
    
    print(f"\nDetailed report saved to: diagnostic_report.json")
    
    return report['overall_health'] == 'HEALTHY'


if __name__ == "__main__":
    main()