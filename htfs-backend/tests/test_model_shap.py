"""
SHAP Model Interpretability and Validation Test

PURPOSE:
Tests the trained LightGBM regression model using SHAP (SHapley Additive exPlanations)
for model explainability and behavior validation.

WHAT IS SHAP?
- SHAP values explain individual predictions by showing each feature's contribution
- Based on game theory (Shapley values) - fair attribution of prediction to features
- For a prediction, SHAP shows: base_value + sum(SHAP_values) = final_prediction
- Positive SHAP value = feature pushes prediction higher (lower default risk)
- Negative SHAP value = feature pushes prediction lower (higher default risk)

WHAT THIS TEST DOES:
1. Loads the trained LightGBM model
2. Creates 5 test farmer profiles (excellent to high-risk)
3. Calculates SHAP values for each prediction
4. Analyzes global feature importance (which features matter most)
5. Explains individual predictions (why each farmer got their score)
6. Validates model behavior against expectations
7. Generates visualization plots (summary, waterfall, bar charts)

VALIDATION CHECKS:
- High-weight config features should have higher SHAP importance
- Excellent farmers should score higher than high-risk farmers
- Important features (bill_payment_consistency) should exceed average importance
- SHAP values should sum correctly to prediction delta from baseline

OUTPUTS:
- Console analysis with feature importance rankings
- Individual farmer explanations with top contributing factors
- SHAP plots saved to shap_plots/ directory
"""

import sys
import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import shap
import pickle
from typing import Dict, List, Tuple, Any

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from app.config import MODEL_FILE_PATH, MODEL_FEATURES, FEATURE_WEIGHTS
from app.models import FarmerInput


class SHAPModelTester:
    """
    SHAP-based model testing and interpretability analysis.
    
    Provides comprehensive model explanation and validation using SHAP values
    to ensure the model behaves as expected and is interpretable.
    """
    
    def __init__(self):
        """Initialize tester with empty state"""
        self.model = None
        self.explainer = None
        self.test_data = None
        self.feature_names = MODEL_FEATURES
        
    def load_model(self) -> bool:
        """
        Load the trained LightGBM model from disk.
        
        Returns:
            bool: True if model loaded successfully, False otherwise
        """
        try:
            if not MODEL_FILE_PATH.exists():
                print(f"Error: Model file not found at {MODEL_FILE_PATH}")
                print("Solution: Run 'python models/train_model.py' to train the model")
                return False
                
            with open(MODEL_FILE_PATH, 'rb') as f:
                model_data = pickle.load(f)
                
            self.model = model_data['model']
            print(f"Model loaded successfully")
            print(f"Model type: {model_data.get('model_type', 'Unknown')}")
            print(f"Training date: {model_data.get('training_date', 'Unknown')}")
            
            return True
            
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    
    def prepare_test_data(self) -> pd.DataFrame:
        """
        Create diverse test farmer profiles for SHAP analysis.
        
        Creates 5 representative farmer profiles spanning the risk spectrum:
        - EXCELLENT_FARMER: Low default risk, all positive indicators
        - GOOD_FARMER: Above average profile
        - AVERAGE_FARMER: Typical middle-ground farmer
        - STRUGGLING_FARMER: Below average, some concerning factors
        - HIGH_RISK_FARMER: High default risk, multiple red flags
        
        Returns:
            pd.DataFrame: Test data with farmer profiles
        """
        # Define test farmer profiles across risk spectrum
        test_samples = {
            'EXCELLENT_FARMER': {
                'bill_payment_consistency': 0.95,
                'farm_efficiency': 8.5,
                'mpesa_average_balance': 35000.0,
                'sacco_score_institutional': 800.0,
                'ndvi': 0.85,
                'drought_risk': 0.10,
                'account_age_months': 60,
                'farm_size': 8.0,
                'land_value': 400000.0,
                'net_income': 200000.0
            },
            'GOOD_FARMER': {
                'bill_payment_consistency': 0.85,
                'farm_efficiency': 7.2,
                'mpesa_average_balance': 20000.0,
                'sacco_score_institutional': 720.0,
                'ndvi': 0.75,
                'drought_risk': 0.20,
                'account_age_months': 36,
                'farm_size': 5.5,
                'land_value': 250000.0,
                'net_income': 120000.0
            },
            'AVERAGE_FARMER': {
                'bill_payment_consistency': 0.70,
                'farm_efficiency': 5.8,
                'mpesa_average_balance': 8500.0,
                'sacco_score_institutional': 650.0,
                'ndvi': 0.65,
                'drought_risk': 0.35,
                'account_age_months': 24,
                'farm_size': 3.2,
                'land_value': 150000.0,
                'net_income': 75000.0
            },
            'STRUGGLING_FARMER': {
                'bill_payment_consistency': 0.55,
                'farm_efficiency': 4.1,
                'mpesa_average_balance': 4500.0,
                'sacco_score_institutional': 580.0,
                'ndvi': 0.45,
                'drought_risk': 0.60,
                'account_age_months': 18,
                'farm_size': 2.1,
                'land_value': 90000.0,
                'net_income': 40000.0
            },
            'HIGH_RISK_FARMER': {
                'bill_payment_consistency': 0.35,
                'farm_efficiency': 2.8,
                'mpesa_average_balance': 2200.0,
                'sacco_score_institutional': 480.0,
                'ndvi': 0.25,
                'drought_risk': 0.80,
                'account_age_months': 8,
                'farm_size': 1.2,
                'land_value': 60000.0,
                'net_income': 18000.0
            }
        }
        
        # Convert dictionary to DataFrame format
        data_rows = []
        farmer_ids = []
        
        for farmer_id, features in test_samples.items():
            data_rows.append([features[col] for col in self.feature_names])
            farmer_ids.append(farmer_id)
        
        self.test_data = pd.DataFrame(data_rows, columns=self.feature_names, index=farmer_ids)
        
        print(f"Prepared test data with {len(self.test_data)} farmer profiles")
        return self.test_data
    
    def initialize_shap_explainer(self) -> bool:
        """
        Initialize SHAP TreeExplainer for LightGBM model.
        
        TreeExplainer is optimized for tree-based models like LightGBM
        and provides exact SHAP values efficiently.
        
        Returns:
            bool: True if explainer initialized successfully, False otherwise
        """
        try:
            # TreeExplainer is optimized for tree-based models (LightGBM, XGBoost, etc.)
            self.explainer = shap.TreeExplainer(self.model)
            print("SHAP TreeExplainer initialized")
            return True
            
        except Exception as e:
            print(f"Error initializing SHAP explainer: {e}")
            return False
    
    def calculate_shap_values(self) -> np.ndarray:
        """
        Calculate SHAP values for all test samples.
        
        SHAP values explain how much each feature contributed to moving
        the prediction away from the base (average) prediction.
        
        Returns:
            np.ndarray: SHAP values matrix (n_samples x n_features)
        """
        try:
            shap_values = self.explainer.shap_values(self.test_data)
            print(f"SHAP values calculated for {len(self.test_data)} samples")
            return shap_values
            
        except Exception as e:
            print(f"Error calculating SHAP values: {e}")
            return None
    
    def analyze_feature_importance(self, shap_values: np.ndarray) -> Dict[str, float]:
        """
        Analyze global feature importance from SHAP values.
        
        Global importance = mean absolute SHAP value across all samples.
        This shows which features have the biggest average impact on predictions.
        
        Args:
            shap_values: SHAP values matrix from calculate_shap_values()
            
        Returns:
            Dict[str, float]: Feature importance rankings (sorted high to low)
        """
        # Calculate mean absolute SHAP values (global importance measure)
        mean_shap_values = np.mean(np.abs(shap_values), axis=0)
        
        # Create and sort feature importance dictionary
        feature_importance = dict(zip(self.feature_names, mean_shap_values))
        sorted_importance = dict(sorted(feature_importance.items(), 
                                     key=lambda x: x[1], reverse=True))
        
        print("\n" + "=" * 60)
        print("Global Feature Importance (SHAP)")
        print("=" * 60)
        
        for i, (feature, importance) in enumerate(sorted_importance.items(), 1):
            config_weight = FEATURE_WEIGHTS.get(feature, 0.0)
            print(f"{i:2d}. {feature:<25} | SHAP: {importance:.4f} | Config: {config_weight:.2f}")
        
        return sorted_importance
    
    def analyze_individual_predictions(self, shap_values: np.ndarray) -> None:
        """
        Analyze individual farmer predictions with SHAP explanations.
        
        For each test farmer, shows:
        - Final repayment score and default probability
        - Top 3 features that increased the score (positive SHAP)
        - Top 3 features that decreased the score (negative SHAP)
        
        Args:
            shap_values: SHAP values matrix from calculate_shap_values()
        """
        # Get model predictions (default probability) and convert to repayment score
        raw_predictions = self.model.predict(self.test_data)
        predictions = 1.0 - raw_predictions  # Repayment score = 1 - default_probability
        
        print("\n" + "=" * 80)
        print("Individual Farmer Analysis")
        print("=" * 80)
        
        for i, farmer_id in enumerate(self.test_data.index):
            pred_score = predictions[i]
            default_prob = 1.0 - pred_score
            
            print(f"\nFarmer: {farmer_id}")
            print(f"  Repayment Score: {pred_score:.3f} | Default Risk: {default_prob:.3f}")
            
            # Get SHAP contributions for this farmer
            farmer_shap = shap_values[i]
            feature_contributions = list(zip(self.feature_names, farmer_shap))
            
            # Sort by SHAP value (most positive to most negative impact)
            feature_contributions.sort(key=lambda x: x[1], reverse=True)
            
            # Show top positive factors (increase repayment score / lower default risk)
            print("  Top Positive Factors (increase repayment score):")
            for feature, shap_val in feature_contributions[:3]:
                if shap_val > 0:
                    feature_val = self.test_data.loc[farmer_id, feature]
                    print(f"    - {feature}: +{shap_val:.4f} (value: {feature_val})")
            
            # Show top negative factors (decrease repayment score / higher default risk)
            print("  Top Negative Factors (decrease repayment score):")
            for feature, shap_val in feature_contributions[-3:]:
                if shap_val < 0:
                    feature_val = self.test_data.loc[farmer_id, feature]
                    print(f"    - {feature}: {shap_val:.4f} (value: {feature_val})")
    
    def validate_model_behavior(self, shap_values: np.ndarray) -> Dict[str, bool]:
        """
        Validate expected model behavior using SHAP analysis.
        
        Runs multiple validation checks:
        1. High-weight features should have higher SHAP importance
        2. Excellent farmers should score higher than high-risk farmers
        3. Bill payment consistency should be important (has weight 1.0)
        4. SHAP values should sum correctly (mathematical consistency check)
        
        Args:
            shap_values: SHAP values matrix from calculate_shap_values()
            
        Returns:
            Dict[str, bool]: Validation results for each test
        """
        validation_results = {}
        
        # ========================================
        # Test 1: High-weight features should be more important
        # ========================================
        mean_shap_values = np.mean(np.abs(shap_values), axis=0)
        feature_importance = dict(zip(self.feature_names, mean_shap_values))
        
        high_weight_features = [f for f, w in FEATURE_WEIGHTS.items() if w == 1.0]
        low_weight_features = [f for f, w in FEATURE_WEIGHTS.items() if w == 0.33]
        
        avg_high_importance = np.mean([feature_importance[f] for f in high_weight_features])
        avg_low_importance = np.mean([feature_importance[f] for f in low_weight_features])
        
        validation_results['high_weight_more_important'] = avg_high_importance > avg_low_importance
        
        # ========================================
        # Test 2: Score ranking should match risk profile
        # ========================================
        raw_predictions = self.model.predict(self.test_data)
        predictions = 1.0 - raw_predictions  # Convert to repayment scores
        
        excellent_idx = list(self.test_data.index).index('EXCELLENT_FARMER')
        high_risk_idx = list(self.test_data.index).index('HIGH_RISK_FARMER')
        
        validation_results['excellent_beats_high_risk'] = predictions[excellent_idx] > predictions[high_risk_idx]
        
        # ========================================
        # Test 3: Bill payment consistency should be important
        # ========================================
        bill_payment_importance = feature_importance['bill_payment_consistency']
        avg_importance = np.mean(list(feature_importance.values()))
        
        validation_results['bill_payment_important'] = bill_payment_importance > avg_importance
        
        # ========================================
        # Test 4: SHAP mathematical consistency
        # ========================================
        # SHAP property: base_value + sum(shap_values) = prediction
        base_value = self.explainer.expected_value
        
        for i in range(len(shap_values)):
            shap_sum = np.sum(shap_values[i])
            prediction = raw_predictions[i]  # Use raw prediction (default probability)
            expected_prediction = base_value + shap_sum
            
            # Allow small numerical tolerance (floating point precision)
            validation_results[f'shap_sum_correct_{i}'] = abs(prediction - expected_prediction) < 0.01
        
        return validation_results
    
    def generate_shap_plots(self, shap_values: np.ndarray, output_dir: str = "shap_plots") -> None:
        """
        Generate SHAP visualization plots.
        
        Creates three types of plots:
        1. Summary plot - Shows feature importance and value distributions
        2. Bar plot - Simple feature importance ranking
        3. Waterfall plots - Individual explanation for each farmer
        
        Args:
            shap_values: SHAP values matrix from calculate_shap_values()
            output_dir: Directory to save plots (created if doesn't exist)
        """
        try:
            # Create output directory
            Path(output_dir).mkdir(exist_ok=True)
            
            # ========================================
            # Plot 1: Summary plot (beeswarm)
            # ========================================
            # Shows feature importance and how feature values affect predictions
            plt.figure(figsize=(10, 8))
            shap.summary_plot(shap_values, self.test_data, 
                            feature_names=self.feature_names, show=False)
            plt.title("SHAP Feature Importance Summary")
            plt.tight_layout()
            plt.savefig(f"{output_dir}/shap_summary.png", dpi=300, bbox_inches='tight')
            plt.close()
            
            # ========================================
            # Plot 2: Bar plot of mean absolute SHAP values
            # ========================================
            # Simple ranking of feature importance
            plt.figure(figsize=(10, 6))
            shap.summary_plot(shap_values, self.test_data, 
                            feature_names=self.feature_names, 
                            plot_type="bar", show=False)
            plt.title("Mean SHAP Feature Importance")
            plt.tight_layout()
            plt.savefig(f"{output_dir}/shap_bar.png", dpi=300, bbox_inches='tight')
            plt.close()
            
            # ========================================
            # Plot 3: Waterfall plots for each farmer
            # ========================================
            # Shows exactly how each feature contributed to individual predictions
            for i, farmer_id in enumerate(self.test_data.index):
                plt.figure(figsize=(10, 6))
                shap.waterfall_plot(
                    shap.Explanation(values=shap_values[i], 
                                   base_values=self.explainer.expected_value,
                                   data=self.test_data.iloc[i].values,
                                   feature_names=self.feature_names),
                    show=False
                )
                plt.title(f"SHAP Explanation: {farmer_id}")
                plt.tight_layout()
                plt.savefig(f"{output_dir}/shap_waterfall_{farmer_id}.png", 
                          dpi=300, bbox_inches='tight')
                plt.close()
            
            print(f"SHAP plots saved to {output_dir}/")
            
        except Exception as e:
            print(f"Warning: Could not generate plots (likely missing display): {e}")
            print("Note: Plots would be generated in a GUI environment")
    
    def run_comprehensive_test(self) -> bool:
        """
        Run comprehensive SHAP-based model test.
        
        Executes full test pipeline:
        1. Load trained model
        2. Prepare test data
        3. Initialize SHAP explainer
        4. Calculate SHAP values
        5. Analyze feature importance
        6. Analyze individual predictions
        7. Validate model behavior
        8. Generate visualization plots
        
        Returns:
            bool: True if all validations pass, False otherwise
        """
        print("=" * 60)
        print("Starting Comprehensive SHAP Model Test")
        print("=" * 60)
        
        # Step 1: Load model
        if not self.load_model():
            return False
        
        # Step 2: Prepare test data
        self.prepare_test_data()
        
        # Step 3: Initialize SHAP explainer
        if not self.initialize_shap_explainer():
            return False
        
        # Step 4: Calculate SHAP values
        shap_values = self.calculate_shap_values()
        if shap_values is None:
            return False
        
        # Step 5: Analyze feature importance
        feature_importance = self.analyze_feature_importance(shap_values)
        
        # Step 6: Analyze individual predictions
        self.analyze_individual_predictions(shap_values)
        
        # Step 7: Validate model behavior
        print("\n" + "=" * 60)
        print("Model Behavior Validation")
        print("=" * 60)
        
        validation_results = self.validate_model_behavior(shap_values)
        
        all_passed = True
        for test_name, passed in validation_results.items():
            status = "PASS" if passed else "FAIL"
            print(f"  {test_name}: {status}")
            if not passed:
                all_passed = False
        
        # Step 8: Generate visualization plots
        print("\nGenerating SHAP Visualizations...")
        self.generate_shap_plots(shap_values)
        
        # ========================================
        # Final summary
        # ========================================
        print("\n" + "=" * 60)
        if all_passed:
            print("SUCCESS: All SHAP tests PASSED! Model behavior is as expected.")
        else:
            print("WARNING: Some SHAP tests FAILED. Review model behavior.")
        
        print(f"Most important features: {list(feature_importance.keys())[:3]}")
        print("Check generated plots for detailed visual analysis")
        
        return all_passed


def main():
    """Main test execution"""
    tester = SHAPModelTester()
    success = tester.run_comprehensive_test()
    
    if success:
        print("\nSHAP model test completed successfully")
    else:
        print("\nSHAP model test failed")
    
    return success


if __name__ == "__main__":
    main()