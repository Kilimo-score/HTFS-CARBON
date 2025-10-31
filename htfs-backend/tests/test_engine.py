"""
Test the unified scoring engine
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models import FarmerInput
from app.scoring import HFTSEngine

def test_basic():
    """Test basic functionality"""
    print("Testing HFTS Unified Engine...")
    
    # Test engine
    engine = HFTSEngine()
    
    if not engine.is_initialized:
        print("Engine failed to initialize")
        print("Make sure the model file exists: models/hfts_model.pkl")
        return False
    
    print("Engine initialized and model loaded")
    
    # Test scoring with inline test data
    farmer_data = {
        "farmer_id": "TEST_FARMER_001",
        "bill_payment_consistency": 0.85,
        "farm_efficiency": 7.2,
        "mpesa_average_balance": 18000.0,
        "sacco_score_institutional": 720.0,
        "ndvi": 0.75,
        "drought_risk": 0.25,
        "account_age_months": 36,
        "farm_size": 4.5,
        "land_value": 200000.0,
        "net_income": 120000.0
    }
    farmer = FarmerInput(**farmer_data)
    result = engine.score_farmer(farmer, "TEST")
    
    print(f"Default Probability: {result.default_probability:.3f}")
    print(f"Repayment Score: {result.repayment_score:.3f}")
    print(f"Risk Category: {result.risk_category}")
    print(f"Loan Amount: {result.recommended_loan_amount_kes} KES")
    print(f"Decision: {result.approval_decision}")
    
    if result.explainability:
        print("Explanations generated")
        for impact in result.explainability.feature_impacts[:3]:
            print(f"   {impact.feature}: {impact.impact:+.3f}")
    
    print("\nEngine test passed!")
    return True

def test_all_farmer_types():
    """Test all sample farmer types"""
    print("\nTesting All Farmer Types...")
    
    engine = HFTSEngine()
    if not engine.is_initialized:
        print("Engine not initialized")
        return False
    
    # Test different risk profiles
    test_farmers = {
        "low_risk": {
            "farmer_id": "LOW_RISK_TEST",
            "bill_payment_consistency": 0.90,
            "farm_efficiency": 8.0,
            "mpesa_average_balance": 25000.0,
            "sacco_score_institutional": 750.0,
            "ndvi": 0.80,
            "drought_risk": 0.20,
            "account_age_months": 48,
            "farm_size": 6.0,
            "land_value": 300000.0,
            "net_income": 150000.0
        },
        "high_risk": {
            "farmer_id": "HIGH_RISK_TEST",
            "bill_payment_consistency": 0.40,
            "farm_efficiency": 3.5,
            "mpesa_average_balance": 4000.0,
            "sacco_score_institutional": 450.0,
            "ndvi": 0.35,
            "drought_risk": 0.70,
            "account_age_months": 12,
            "farm_size": 1.8,
            "land_value": 80000.0,
            "net_income": 35000.0
        }
    }
    
    for farmer_type, farmer_data in test_farmers.items():
        farmer = FarmerInput(**farmer_data)
        result = engine.score_farmer(farmer, farmer_type)
        
        print(f"{farmer_type}: {result.default_probability:.3f} default prob, {result.risk_category}, {result.recommended_loan_amount_kes} KES")
    
    return True

if __name__ == "__main__":
    success = True
    
    success &= test_basic()
    success &= test_all_farmer_types()
    
    if success:
        print("\nAll tests passed!")
        print("Run: python main.py")
        print("Or: uvicorn main:app --reload")
    else:
        print("\nSome tests failed")
    
    sys.exit(0 if success else 1)