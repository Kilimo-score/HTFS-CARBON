#!/usr/bin/env python3
"""
Configuration validation tests for HFTS backend
Tests feature definitions, risk categories, and business logic
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app.config import (
    MODEL_FEATURES, 
    FEATURE_CONSTRAINTS, 
    FEATURE_WEIGHTS,
    RISK_CATEGORIES,
    get_risk_category,
    get_loan_recommendation,
    validate_feature_value,
    get_weighted_features,
    get_high_impact_features
)

def test_config():
    print("Testing HFTS Configuration")
    print("=" * 50)
    
    all_tests_passed = True
    
    # Test 1: Feature constraints coverage
    print("Test 1: Feature constraints coverage")
    missing_constraints = []
    for feature in MODEL_FEATURES:
        if feature not in FEATURE_CONSTRAINTS:
            missing_constraints.append(feature)
    
    if missing_constraints:
        print(f"FAIL: Missing constraints for: {missing_constraints}")
        all_tests_passed = False
    else:
        print(f"PASS: All {len(MODEL_FEATURES)} features have constraints")
    
    # Test 2: Feature weights coverage
    print("\nTest 2: Feature weights coverage")
    missing_weights = []
    for feature in MODEL_FEATURES:
        if feature not in FEATURE_WEIGHTS:
            missing_weights.append(feature)
    
    if missing_weights:
        print(f"FAIL: Missing weights for: {missing_weights}")
        all_tests_passed = False
    else:
        print(f"PASS: All {len(MODEL_FEATURES)} features have weights")
    
    # Test 3: Risk category thresholds
    print("\nTest 3: Risk category thresholds")
    test_cases = [
        (0.05, "VERY_LOW_RISK"),
        (0.15, "LOW_RISK"), 
        (0.35, "MEDIUM_RISK"),
        (0.75, "HIGH_RISK")
    ]
    
    for prob, expected in test_cases:
        result = get_risk_category(prob)
        if result != expected:
            print(f"FAIL: Expected {expected} for prob {prob}, got {result}")
            all_tests_passed = False
        else:
            print(f"PASS: {prob} -> {result}")
    
    # Test 4: Loan recommendations
    print("\nTest 4: Loan recommendations")
    for risk_cat in RISK_CATEGORIES.keys():
        rec = get_loan_recommendation(risk_cat, 0.7)
        if not rec:
            print(f"FAIL: No recommendation for {risk_cat}")
            all_tests_passed = False
        else:
            required_fields = ['risk_category', 'recommended_loan_amount_kes', 
                             'loan_term_months', 'interest_rate_annual', 'approval_decision']
            missing_fields = [field for field in required_fields if field not in rec]
            if missing_fields:
                print(f"FAIL: Missing fields in {risk_cat} recommendation: {missing_fields}")
                all_tests_passed = False
            else:
                print(f"PASS: {risk_cat} recommendation complete")
    
    # Test 5: Feature validation
    print("\nTest 5: Feature validation")
    test_validations = [
        ("bill_payment_consistency", 0.8, True),
        ("bill_payment_consistency", 1.5, False),
        ("farm_efficiency", 5.0, True),
        ("farm_efficiency", -1.0, False),
        ("sacco_score_institutional", 700.0, True),
        ("sacco_score_institutional", 200.0, False)
    ]
    
    for feature, value, expected_valid in test_validations:
        is_valid = validate_feature_value(feature, value)
        if is_valid != expected_valid:
            print(f"FAIL: {feature}={value} validation expected {expected_valid}, got {is_valid}")
            all_tests_passed = False
        else:
            print(f"PASS: {feature}={value} validation correct")
    
    # Test 6: Weighted features
    print("\nTest 6: Weighted features")
    weighted_features = get_weighted_features()
    high_impact_features = get_high_impact_features()
    
    if len(weighted_features) != len(MODEL_FEATURES):
        print(f"FAIL: Expected {len(MODEL_FEATURES)} weighted features, got {len(weighted_features)}")
        all_tests_passed = False
    else:
        print(f"PASS: All features have weights")
    
    expected_high_impact = 3  # bill_payment_consistency, farm_efficiency, mpesa_average_balance
    if len(high_impact_features) != expected_high_impact:
        print(f"FAIL: Expected {expected_high_impact} high-impact features, got {len(high_impact_features)}")
        all_tests_passed = False
    else:
        print(f"PASS: {len(high_impact_features)} high-impact features identified")
    
    # Test 7: Feature count
    print(f"\nTest 7: Feature count")
    expected_count = 10  # Based on actual MODEL_FEATURES
    actual_count = len(MODEL_FEATURES)
    if actual_count != expected_count:
        print(f"FAIL: Expected {expected_count} features, got {actual_count}")
        all_tests_passed = False
    else:
        print(f"PASS: Correct feature count: {actual_count}")
    
    print("\n" + "=" * 50)
    if all_tests_passed:
        print("All configuration tests passed!")
    else:
        print("Some configuration tests failed!")
    
    return all_tests_passed

if __name__ == "__main__":
    success = test_config()
    sys.exit(0 if success else 1)