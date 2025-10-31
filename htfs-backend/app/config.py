"""
HFTS Backend API Configuration Management
Centralized configuration for model paths, business rules, and feature definitions
"""

import os
from typing import List, Dict, Any
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"

# Model Configuration
MODEL_FILE_PATH = MODEL_DIR / "hfts_model.pkl"

# Training Data Configuration
TRAINING_DATA_PATH = DATA_DIR / "training_data.csv"
VALIDATION_DATA_PATH = DATA_DIR / "validation_data.csv"
TEST_DATA_PATH = DATA_DIR / "test_data.csv"

# Feature definitions for the ML model (upgraded with weighted feature system)
MODEL_FEATURES = [
    "bill_payment_consistency",
    "farm_efficiency", 
    "mpesa_average_balance",
    "sacco_score_institutional",
    "ndvi",
    "drought_risk",
    "account_age_months",
    "farm_size",
    "land_value",
    "net_income"
]

# Feature weights from weights.py (for model training and feature importance)
FEATURE_WEIGHTS = {
    # TIER 1: HIGH (Weight: 1.00) - Core Behavior & Efficiency
    "bill_payment_consistency": 1.00,
    "farm_efficiency": 1.00,
    "mpesa_average_balance": 1.00,
    
    # TIER 2: MEDIUM (Weight: 0.67) - Context & Stability  
    "sacco_score_institutional": 0.67,
    "ndvi": 0.67,
    "drought_risk": 0.67,
    "account_age_months": 0.67,
    
    # TIER 3: LOW (Weight: 0.33) - Scale & Collateral
    "farm_size": 0.33,
    "land_value": 0.33,
    "net_income": 0.33
}

# Categorical features that need special handling
CATEGORICAL_FEATURES = [
    # No categorical features in the new model - all are continuous/numeric
]

# Risk Category Thresholds (based on default probability)
VERY_LOW_RISK_THRESHOLD = 0.10  # < 10% default probability
LOW_RISK_THRESHOLD = 0.25       # < 25% default probability  
MEDIUM_RISK_THRESHOLD = 0.50    # < 50% default probability
# > 50% = HIGH_RISK

# Risk Categories and Loan Configurations
RISK_CATEGORIES = {
    "VERY_LOW_RISK": {
        "name": "Very Low Risk",
        "max_default_prob": 0.10,
        "loan_amount_range": (30000, 100000),
        "interest_rate": 12.0,
        "max_term_months": 12,
        "decision": "APPROVED"
    },
    "LOW_RISK": {
        "name": "Low Risk", 
        "max_default_prob": 0.25,
        "loan_amount_range": (15000, 50000),
        "interest_rate": 15.0,
        "max_term_months": 8,
        "decision": "APPROVED"
    },
    "MEDIUM_RISK": {
        "name": "Medium Risk",
        "max_default_prob": 0.50,
        "loan_amount_range": (5000, 25000),
        "interest_rate": 22.0,
        "max_term_months": 6,
        "decision": "MANUAL_REVIEW"
    },
    "HIGH_RISK": {
        "name": "High Risk",
        "max_default_prob": 1.0,
        "loan_amount_range": (1000, 10000),
        "interest_rate": 28.0,
        "max_term_months": 3,
        "decision": "DENIED"
    }
}

# This section removed - replaced by RISK_CATEGORIES above

# Feature validation constraints (updated for new feature set)
FEATURE_CONSTRAINTS = {
    "bill_payment_consistency": {
        "type": float,
        "min": 0.0,
        "max": 1.0,
        "description": "Percentage of months with utility bill payments via M-Pesa"
    },
    "farm_efficiency": {
        "type": float,
        "min": 0.0,
        "max": 10.0,
        "description": "Farm productivity efficiency score (yield per acre normalized)"
    },
    "mpesa_average_balance": {
        "type": float,
        "min": 0.0,
        "max": 500000.0,
        "description": "Average M-Pesa wallet balance over 6 months (KES)"
    },
    "sacco_score_institutional": {
        "type": float,
        "min": 300.0,
        "max": 850.0,
        "description": "SACCO institutional credit score (similar to FICO scale)"
    },
    "ndvi": {
        "type": float,
        "min": -1.0,
        "max": 1.0,
        "description": "Normalized Difference Vegetation Index (satellite crop health)"
    },
    "drought_risk": {
        "type": float,
        "min": 0.0,
        "max": 1.0,
        "description": "Drought risk probability for farm location (0=low, 1=high)"
    },
    "account_age_months": {
        "type": int,
        "min": 1,
        "max": 120,
        "description": "Months since first M-Pesa account creation"
    },
    "farm_size": {
        "type": float,
        "min": 0.1,
        "max": 50.0,
        "description": "Farm size in acres (satellite verified)"
    },
    "land_value": {
        "type": float,
        "min": 10000.0,
        "max": 5000000.0,
        "description": "Estimated land value in KES (per acre basis)"
    },
    "net_income": {
        "type": float,
        "min": 0.0,
        "max": 1000000.0,
        "description": "Annual net farm income in KES (estimated from sales data)"
    }
}

# Performance requirements (in seconds)
PERFORMANCE_LIMITS = {
    "single_farmer_scoring": 2.0,
    "batch_processing_1000": 30.0,
    "drought_simulation_500": 10.0
}

# Batch processing limits
BATCH_LIMITS = {
    "max_farmers_per_batch": 1000
}

# Feedback generation configuration (updated for new features)
FEEDBACK_CONFIG = {
    "min_impact_threshold": 0.01,  # Minimum SHAP value to include in feedback
    "max_feedback_items": 5,       # Maximum number of feedback items to return
    "improvement_suggestions": {
        "bill_payment_consistency": "Pay utility bills regularly through M-Pesa to demonstrate financial reliability",
        "farm_efficiency": "Improve farm productivity through better crop management, irrigation, or modern farming techniques",
        "mpesa_average_balance": "Maintain higher average M-Pesa balance to show financial stability and cash flow management",
        "sacco_score_institutional": "Build credit history with your SACCO through regular savings and timely loan repayments",
        "ndvi": "Improve crop health through better fertilization, pest control, and irrigation practices",
        "drought_risk": "Implement drought mitigation strategies like water harvesting, drought-resistant crops, or irrigation",
        "account_age_months": "Continue building your M-Pesa transaction history over time to establish financial credibility",
        "farm_size": "Consider optimizing current land use efficiency before expanding farm size",
        "land_value": "Invest in land improvements like soil conservation, irrigation infrastructure, or permanent crops",
        "net_income": "Increase farm profitability through value addition, better market access, or crop diversification"
    }
}

# Drought simulation removed - not part of the upgraded model

def get_risk_category(default_probability: float) -> str:
    """
    Determine risk category based on default probability
    
    Args:
        default_probability: Probability of default (0-1)
        
    Returns:
        Risk category string
    """
    if default_probability <= VERY_LOW_RISK_THRESHOLD:
        return "VERY_LOW_RISK"
    elif default_probability <= LOW_RISK_THRESHOLD:
        return "LOW_RISK"
    elif default_probability <= MEDIUM_RISK_THRESHOLD:
        return "MEDIUM_RISK"
    else:
        return "HIGH_RISK"

def get_loan_recommendation(risk_category: str, farmer_profile_score: float = 0.5) -> Dict[str, Any]:
    """
    Get loan recommendation based on risk category and farmer profile
    
    Args:
        risk_category: Risk category from get_risk_category()
        farmer_profile_score: Additional scoring factor (0-1)
        
    Returns:
        Dictionary with loan recommendations
    """
    if risk_category not in RISK_CATEGORIES:
        return None
        
    risk_config = RISK_CATEGORIES[risk_category]
    
    # Calculate loan amount based on risk and profile
    min_amount, max_amount = risk_config["loan_amount_range"]
    recommended_amount = int(min_amount + (max_amount - min_amount) * farmer_profile_score)
    
    # Calculate term based on risk
    max_term = risk_config["max_term_months"]
    recommended_term = max(3, int(max_term * farmer_profile_score))
    
    return {
        "risk_category": risk_category,
        "recommended_loan_amount_kes": recommended_amount,
        "loan_term_months": recommended_term,
        "interest_rate_annual": risk_config["interest_rate"],
        "approval_decision": risk_config["decision"]
    }

# This function removed - replaced by get_loan_recommendation() above

def get_weighted_features() -> List[str]:
    """
    Get list of features with non-zero weights for model training
    
    Returns:
        List of feature names with weight > 0
    """
    return [feature for feature, weight in FEATURE_WEIGHTS.items() if weight > 0.0]

def get_feature_weight(feature_name: str) -> float:
    """
    Get the weight for a specific feature
    
    Args:
        feature_name: Name of the feature
        
    Returns:
        Weight value (0.0 to 1.0)
    """
    return FEATURE_WEIGHTS.get(feature_name, 0.0)

def get_high_impact_features() -> List[str]:
    """
    Get features with high impact (weight = 1.0)
    
    Returns:
        List of high-impact feature names
    """
    return [feature for feature, weight in FEATURE_WEIGHTS.items() if weight == 1.0]

def get_training_data_paths() -> Dict[str, Path]:
    """
    Get paths to training data CSV files
    
    Returns:
        Dictionary with data split names and their file paths
    """
    return {
        "training": TRAINING_DATA_PATH,
        "validation": VALIDATION_DATA_PATH,
        "test": TEST_DATA_PATH
    }

def validate_feature_value(feature_name: str, value: Any) -> bool:
    """
    Validate a feature value against defined constraints
    
    Args:
        feature_name: Name of the feature
        value: Value to validate
        
    Returns:
        True if valid, False otherwise
    """
    if feature_name not in FEATURE_CONSTRAINTS:
        return False
        
    constraints = FEATURE_CONSTRAINTS[feature_name]
    
    # Type check
    if not isinstance(value, constraints["type"]):
        return False
    
    # Range checks
    if constraints.get("min") is not None and value < constraints["min"]:
        return False
    if constraints.get("max") is not None and value > constraints["max"]:
        return False
        
    return True

# Environment variable overrides
def load_env_config():
    """Load configuration from environment variables if available"""
    global VERY_LOW_RISK_THRESHOLD, LOW_RISK_THRESHOLD, MEDIUM_RISK_THRESHOLD, MODEL_FILE_PATH
    
    # Override risk thresholds from environment
    VERY_LOW_RISK_THRESHOLD = float(os.getenv("VERY_LOW_RISK_THRESHOLD", VERY_LOW_RISK_THRESHOLD))
    LOW_RISK_THRESHOLD = float(os.getenv("LOW_RISK_THRESHOLD", LOW_RISK_THRESHOLD))
    MEDIUM_RISK_THRESHOLD = float(os.getenv("MEDIUM_RISK_THRESHOLD", MEDIUM_RISK_THRESHOLD))
    
    # Override model path from environment
    if os.getenv("MODEL_PATH"):
        MODEL_FILE_PATH = Path(os.getenv("MODEL_PATH"))

# Load environment configuration on import
load_env_config()