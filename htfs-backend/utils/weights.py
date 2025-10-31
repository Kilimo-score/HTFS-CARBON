"""
Configuration file for Farmer Loan Trustworthiness Model.

This file defines the relative importance (weights) of different features
used to predict loan trustworthiness.

The weighting philosophy is intentionally designed for FINANCIAL INCLUSION:
- It PRIORITIZES behavioral reliability and operational efficiency.
- It DE-PRIORITIZES scale (farm size) and existing wealth (land value).

This model aims to identify farmers who are skilled and reliable,
regardless of the size of their operation.
"""

# --- 1. TIER DEFINITIONS ---
# Define the relative importance of each tier.
# These values are conceptual and guide model evaluation.
# A feature in the 'HIGH' tier is hypothesized to be 3x more important
# than one in the 'LOW' tier.
TIER_WEIGHTS = {
    "HIGH": 3.0,
    "MEDIUM": 2.0,
    "LOW": 1.0,
    "ZERO": 0.0  # For redundant or replaced features
}


# --- 2. FEATURE DEFINITIONS AND WEIGHTING ---
# Each feature is assigned to a tier with a clear explanation
# for its inclusion and hypothesized importance.

FEATURES = [
    # --- TIER 1: HIGH IMPORTANCE (Core Behavior & Efficiency) ---
    # These features are hypothesized to be the strongest predictors of
    # trustworthiness and are accessible to all farmers, regardless of scale.
    {
        "name": "bill_payment_consistency",
        "tier": "HIGH",
        "category": "Behavioral",
        "explanation": "The strongest proxy for 'willingness to pay'. Purely behavioral and independent of wealth or farm size."
    },
    {
        "name": "farm_efficiency",
        "tier": "HIGH",
        "category": "Agricultural",
        "explanation": "Measures 'throughput' (e.g., profit/acre). This metric measures a farmer's skill and normalizes for size. A small, efficient farm is a better risk than a large, inefficient one."
    },
    {
        "name": "mpesa_average_balance",
        "tier": "HIGH",
        "category": "Financial",
        "explanation": "A direct, real-time measure of cash flow management and liquidity. A stable balance indicates good financial discipline."
    },

    # --- TIER 2: MEDIUM IMPORTANCE (Context & Stability) ---
    # These features provide crucial context for the Tier 1 behaviors
    # and confirm the stability of the farmer's environment.
    {
        "name": "sacco_score_institutional",
        "tier": "MEDIUM",
        "category": "Behavioral",
        "explanation": "Measures the quality and stability of the farmer's financial ecosystem (credibility of the SACCO, behavior of its members). A good group reduces individual risk."
    },
    {
        "name": "ndvi",
        "tier": "MEDIUM",
        "category": "Agricultural",
        "explanation": "Real-time indicator of current crop health and potential harvest size. A direct measure of 'ability to pay' from the upcoming harvest."
    },
    {
        "name": "drought_risk",
        "tier": "MEDIUM",
        "category": "Agricultural",
        "explanation": "The primary external risk factor. A high-drought area poses a risk to all farmers, regardless of skill."
    },
    {
        "name": "account_age_months",
        "tier": "MEDIUM",
        "category": "Behavioral",
        "explanation": "A classic proxy for stability and loyalty. Longer relationships are lower risk."
    },

    # --- TIER 3: LOW IMPORTANCE (Scale & Collateral) ---
    # These features are included but intentionally de-prioritized
    # to ensure the model focuses on accessibility over wealth.
    {
        "name": "farm_size",
        "tier": "LOW",
        "category": "Agricultural",
        "explanation": "Intentionally low weight. Used as a denominator for 'farm_efficiency' but is not a good predictor of skill on its own."
    },
    {
        "name": "land_value",
        "tier": "LOW",
        "category": "Financial",
        "explanation": "A measure of wealth/collateral, not skill or cash flow. Weighting this high would bias the model against smallholders."
    },
    {
        "name": "net_income",
        "tier": "LOW",
        "category": "Financial",
        "explanation": "Hypothesized to be highly correlated with 'farm_size'. 'Farm_efficiency' is the superior, scale-normalized version of this metric."
    },
    
    # --- TIER ZERO: REDUNDANT FEATURES ---
    # Kept for documentation, but weighted at zero as their predictive
    # power is captured by other, better features.
    {
        "name": "average_rainfall",
        "tier": "ZERO",
        "category": "Agricultural",
        "explanation": "Redundant. This data is fully captured by the more sophisticated 'drought_risk' metric."
    },
    {
        "name": "cooperative_member",
        "tier": "ZERO",
        "category": "Behavioral",
        "explanation": "Redundant. This simple (Yes/No) feature is replaced by the much more descriptive 'sacco_score_institutional'."
    }
]

def get_model_weights():
    """
    Returns a simple dictionary mapping feature names to their
    conceptual numerical weights based on their tier.
    """
    weights = {}
    for feature in FEATURES:
        tier = feature["tier"]
        weight = TIER_WEIGHTS.get(tier, 0.0)
        weights[feature["name"]] = weight
    
    return weights

def print_feature_summary():
    """
    Prints a summary of the model's weighting philosophy.
    """
    print("--- Farmer Loan Model: Weighting Philosophy ---")
    print(f"Goal: Prioritize accessibility, efficiency, and behavior.\n")
    
    for tier_name, tier_weight in TIER_WEIGHTS.items():
        if tier_weight == 0.0:
            continue
        print(f"\n--- TIER: {tier_name} (Conceptual Weight: {tier_weight}) ---")
        tier_features = [f["name"] for f in FEATURES if f["tier"] == tier_name]
        if tier_features:
            for f_name in tier_features:
                print(f"  - {f_name}")
        else:
            print("  (No features in this tier)")

if __name__ == "__main__":
    # This block runs if you execute the script directly
    # e.g., > python weights.py
    
    print_feature_summary()
    
    final_weights = get_model_weights()
    print("\n\n--- Conceptual Numerical Weights ---")
    import json
    print(json.dumps(final_weights, indent=2))

