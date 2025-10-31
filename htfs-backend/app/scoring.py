"""
HFTS Scoring Engine - Unified engine that works with pickle models
Works the same way for both mock and real trained models
"""

import pickle
import numpy as np
from typing import List, Dict, Any, Tuple, Optional
from pathlib import Path
import shap
from .models import FarmerInput, TrustScoreResponse, FeatureImpact, ExplainabilityResponse
from .config import (
    MODEL_FILE_PATH, MODEL_FEATURES, FEEDBACK_CONFIG
)

class HFTSEngine:
    """
    Unified HFTS scoring engine that loads and uses pickle models
    Works with both mock models (for development) and real trained models (for production)
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = Path(model_path) if model_path else MODEL_FILE_PATH
        self.model = None
        self.model_data = None
        self.explainer = None
        self.is_initialized = False
        
        # Try to load the model
        self.load_model()
    
    def load_model(self) -> bool:
        """
        Load the ML model from pickle file
        Returns True if successful, False otherwise
        """
        try:
            if not self.model_path.exists():
                print(f"❌ Model file not found: {self.model_path}")
                print("💡 Try running: python models/train_model.py")
                return False
            
            # Import the model class first to avoid pickle issues
            import sys
            import os
            models_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models')
            sys.path.insert(0, models_dir)
            
            # Load the trained model directly
            # Load the pickle file
            with open(self.model_path, 'rb') as f:
                self.model_data = pickle.load(f)
            
            # Check for new trained model format (LightGBM)
            if 'model' in self.model_data and 'model_type' in self.model_data:
                # New trained model format
                self.model = self.model_data['model']  # The actual LightGBM model
                print(f"✅ Loaded trained {self.model_data.get('model_type', 'Unknown')} model")
                print(f"🤖 Algorithm: {self.model_data.get('model_info', {}).get('algorithm', 'Unknown')}")
            elif 'scoring_rules' in self.model_data:
                # Old mock model format with scoring rules
                self.scoring_rules = self.model_data['scoring_rules']
                self.model = self.model_data  # Keep reference to full data
                print("✅ Loaded mock model with scoring rules")
            else:
                # Unrecognized format
                print("⚠️ Unrecognized model format, please regenerate model")
                print(f"Available keys: {list(self.model_data.keys())}")
                return False
            
            # Initialize SHAP explainer for the model
            if hasattr(self.model, 'predict'):
                # Create sample data for SHAP background (10 features)
                background_data = np.array([
                    # [bill_consistency, farm_eff, mpesa_bal, sacco_score, ndvi, drought_risk, account_age, farm_size, land_value, net_income]
                    [0.75, 6.0, 15000.0, 650.0, 0.65, 0.35, 30, 4.0, 200000.0, 100000.0],  # Average farmer
                    [0.45, 3.0, 5000.0, 450.0, 0.35, 0.75, 12, 2.0, 100000.0, 40000.0],   # Low-resource farmer
                    [0.95, 8.5, 35000.0, 800.0, 0.85, 0.15, 60, 8.0, 400000.0, 200000.0]  # High-resource farmer
                ])
                
                # For LightGBM models, use TreeExplainer if available
                try:
                    if 'lightgbm' in str(type(self.model)).lower():
                        self.explainer = shap.TreeExplainer(self.model)
                    else:
                        self.explainer = shap.Explainer(self.model.predict, background_data)
                except Exception as e:
                    print(f"⚠️ SHAP explainer initialization failed: {e}")
                    self.explainer = None
            
            self.is_initialized = True
            print(f"✅ Model loaded successfully from {self.model_path}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to load model: {e}")
            self.is_initialized = False
            return False
    
    def prepare_features(self, farmer_data: FarmerInput) -> List[float]:
        """
        Convert farmer input to model feature array (updated for new feature set)
        Ensures features are in the correct order for the model
        """
        features = [
            farmer_data.bill_payment_consistency,
            farmer_data.farm_efficiency,
            farmer_data.mpesa_average_balance,
            farmer_data.sacco_score_institutional,
            farmer_data.ndvi,
            farmer_data.drought_risk,
            float(farmer_data.account_age_months),
            farmer_data.farm_size,
            farmer_data.land_value,
            farmer_data.net_income
        ]
        return features
    
    def get_trust_score(self, farmer_data: FarmerInput) -> float:
        """
        Calculate trust score using the loaded model
        """
        if not self.is_initialized:
            raise Exception("Model not initialized. Cannot calculate trust score.")
        
        # Prepare features
        features = self.prepare_features(farmer_data)
        
        # Check model type and use appropriate prediction method
        if hasattr(self, 'scoring_rules'):
            # Old mock model with scoring rules
            score = self._predict_with_rules(features)
        elif hasattr(self.model, 'predict'):
            # New trained LightGBM binary classifier
            feature_array = np.array([features])
            prediction = self.model.predict(feature_array)
            
            # Handle different prediction formats
            if isinstance(prediction, np.ndarray):
                default_probability = float(prediction[0])
            else:
                default_probability = float(prediction)
            
            # Convert default probability to repayment score
            # LightGBM binary classifier returns P(default), we want P(repayment)
            score = 1.0 - default_probability
        else:
            raise Exception("Unknown model type - no prediction method available")
        
        # Ensure score is between 0 and 1
        return max(0.0, min(1.0, score))
    
    def _predict_with_rules(self, features: List[float]) -> float:
        """
        Predict using the new weighted scoring system (updated for new features)
        """
        from .config import FEATURE_WEIGHTS
        
        score = 0.0
        
        # Extract features (10 features now)
        bill_consistency = features[0]
        farm_efficiency = features[1]
        mpesa_balance = features[2]
        sacco_score = features[3]
        ndvi = features[4]
        drought_risk = features[5]
        account_age = features[6]
        farm_size = features[7]
        land_value = features[8]
        net_income = features[9]
        
        # TIER 1: HIGH IMPACT FEATURES (Weight: 1.00)
        
        # Bill payment consistency (direct weighted score)
        score += bill_consistency * FEATURE_WEIGHTS["bill_payment_consistency"] * 0.15
        
        # Farm efficiency (normalized to 0-1 scale)
        efficiency_normalized = min(1.0, farm_efficiency / 10.0)
        score += efficiency_normalized * FEATURE_WEIGHTS["farm_efficiency"] * 0.15
        
        # M-Pesa average balance (normalized)
        balance_normalized = min(1.0, mpesa_balance / 50000.0)  # Cap at 50k for normalization
        score += balance_normalized * FEATURE_WEIGHTS["mpesa_average_balance"] * 0.15
        
        # TIER 2: MEDIUM IMPACT FEATURES (Weight: 0.67)
        
        # SACCO score (normalized from 300-850 to 0-1)
        sacco_normalized = (sacco_score - 300.0) / 550.0
        score += sacco_normalized * FEATURE_WEIGHTS["sacco_score_institutional"] * 0.10
        
        # NDVI (already 0-1, but shift from -1,1 to 0,1)
        ndvi_normalized = (ndvi + 1.0) / 2.0
        score += ndvi_normalized * FEATURE_WEIGHTS["ndvi"] * 0.10
        
        # Drought risk (inverted - lower risk is better)
        drought_score = (1.0 - drought_risk) * FEATURE_WEIGHTS["drought_risk"] * 0.10
        score += drought_score
        
        # Account age (normalized)
        age_normalized = min(1.0, account_age / 60.0)  # Cap at 60 months
        score += age_normalized * FEATURE_WEIGHTS["account_age_months"] * 0.08
        
        # TIER 3: LOW IMPACT FEATURES (Weight: 0.33)
        
        # Farm size (normalized)
        size_normalized = min(1.0, farm_size / 10.0)  # Cap at 10 acres
        score += size_normalized * FEATURE_WEIGHTS["farm_size"] * 0.05
        
        # Land value (normalized)
        value_normalized = min(1.0, land_value / 500000.0)  # Cap at 500k
        score += value_normalized * FEATURE_WEIGHTS["land_value"] * 0.05
        
        # Net income (normalized)
        income_normalized = min(1.0, net_income / 200000.0)  # Cap at 200k
        score += income_normalized * FEATURE_WEIGHTS["net_income"] * 0.05
        
        # Add small random noise for realism
        import random
        noise = random.uniform(-0.02, 0.02)
        score += noise
        
        # Ensure score is between 0 and 1
        return max(0.0, min(1.0, score))
    
    def get_explanation(self, farmer_data: FarmerInput, trust_score: float) -> ExplainabilityResponse:
        """
        Generate SHAP-based explanations for the trust score
        """
        if not self.is_initialized or not self.explainer:
            return None
        
        try:
            # Prepare features
            features = self.prepare_features(farmer_data)
            feature_array = np.array([features])
            
            # Get SHAP values
            shap_values = self.explainer(feature_array)
            
            # Extract SHAP values (handle different SHAP output formats)
            if hasattr(shap_values, 'values'):
                impacts = shap_values.values[0]
            else:
                impacts = shap_values[0]
            
            # Get base score
            if hasattr(shap_values, 'base_values'):
                base_score = float(shap_values.base_values[0])
            else:
                base_score = 0.65  # Default base score
            
            # Create feature impact objects
            feature_impacts = []
            for i, feature_name in enumerate(MODEL_FEATURES):
                impact = FeatureImpact(
                    feature=feature_name,
                    impact=float(impacts[i]),
                    value=features[i]
                )
                feature_impacts.append(impact)
            
            return ExplainabilityResponse(
                base_score=base_score,
                feature_impacts=feature_impacts
            )
            
        except Exception as e:
            print(f"⚠️ SHAP explanation failed: {e}")
            return self._generate_fallback_explanation(farmer_data, trust_score)
    

    
    def generate_feedback(self, farmer_data: FarmerInput, feature_impacts: List[FeatureImpact]) -> List[str]:
        """
        Generate actionable feedback based on feature impacts
        """
        feedback = []
        
        # Sort impacts by most negative first
        negative_impacts = [f for f in feature_impacts if f.impact < -0.02]
        negative_impacts.sort(key=lambda x: x.impact)
        
        for impact in negative_impacts[:FEEDBACK_CONFIG["max_feedback_items"]]:
            if impact.feature in FEEDBACK_CONFIG["improvement_suggestions"]:
                suggestion = FEEDBACK_CONFIG["improvement_suggestions"][impact.feature]
                
                # Add specific context
                if impact.feature == "farm_size_hectares" and impact.value < 2.0:
                    suggestion += f" (current: {impact.value} hectares)"
                elif impact.feature == "county_avg_yield_for_crop" and impact.value < 2.0:
                    suggestion += f" (current: {impact.value} tons/hectare)"
                elif impact.feature == "county_avg_rainfall" and impact.value < 600:
                    suggestion += f" (current: {impact.value}mm)"
                elif impact.feature == "simulated_ndvi_score" and impact.value < 0.5:
                    suggestion += f" (current: {impact.value})"
                
                feedback.append(suggestion)
        
        return feedback
    
    # Old make_lending_decision method removed - replaced by new multi-output approach
    
    def score_farmer(self, farmer_data: FarmerInput, farmer_id: Optional[str] = None) -> TrustScoreResponse:
        """
        Complete farmer scoring workflow with multi-output model
        """
        if not self.is_initialized:
            raise Exception("Scoring engine not initialized")
        
        # Calculate default probability (convert old trust score to default probability)
        trust_score = self.get_trust_score(farmer_data)
        default_probability = 1.0 - trust_score  # Simple conversion for now
        repayment_score = trust_score
        
        # Get risk category and loan recommendation
        from .config import get_risk_category, get_loan_recommendation
        risk_category = get_risk_category(default_probability)
        
        # Calculate farmer profile score for loan sizing (updated for new features)
        features = self.prepare_features(farmer_data)
        # Use high-impact features: bill_consistency, farm_efficiency, mpesa_balance
        profile_score = min(1.0, (
            features[0] +  # bill_payment_consistency (0-1)
            features[1] / 10.0 +  # farm_efficiency (0-10 normalized to 0-1)
            min(features[2] / 50000.0, 1.0)  # mpesa_balance (normalized, capped at 1.0)
        ) / 3.0)
        
        loan_rec = get_loan_recommendation(risk_category, profile_score)
        
        # Get explanation
        explanation = self.get_explanation(farmer_data, repayment_score)
        
        # Generate primary risk factors
        risk_factors = []
        if hasattr(explanation, 'feature_impacts'):
            # Get top 3 most impactful features
            sorted_impacts = sorted(explanation.feature_impacts, key=lambda x: abs(x.impact), reverse=True)
            risk_factors = sorted_impacts[:3]
        
        if not risk_factors:
            risk_factors = [ # Default
                FeatureImpact(feature="stable_income", impact=-0.1, value=1),
                FeatureImpact(feature="cooperative_member", impact=-0.05, value=1)
            ]
        
        return TrustScoreResponse(
            farmer_id=farmer_id or farmer_data.farmer_id,
            default_probability=default_probability,
            repayment_score=repayment_score,
            risk_category=risk_category,
            recommended_loan_amount_kes=loan_rec['recommended_loan_amount_kes'],
            loan_term_months=loan_rec['loan_term_months'],
            interest_rate_annual=loan_rec['interest_rate_annual'],
            repayment_confidence=min(1.0, repayment_score + 0.1),  # Slight boost for confidence
            primary_risk_factors=risk_factors,
            approval_decision=loan_rec['approval_decision'],
            explainability=explanation
        )
    
    # Drought simulation removed - not part of upgraded model

# Global engine instance
_engine_instance = None

def get_engine() -> HFTSEngine:
    """
    Get the global scoring engine instance (singleton pattern)
    """
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = HFTSEngine()
    return _engine_instance

def reset_engine():
    """
    Reset the global engine instance (useful for testing)
    """
    global _engine_instance
    _engine_instance = None