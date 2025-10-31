export interface FarmerData {
  farmer_id: string;
  // TIER 1: HIGH IMPACT FEATURES (Weight: 1.00)
  bill_payment_consistency: number;
  farm_efficiency: number;
  mpesa_average_balance: number;
  // TIER 2: MEDIUM IMPACT FEATURES (Weight: 0.67)
  sacco_score_institutional: number;
  ndvi: number;
  drought_risk: number;
  account_age_months: number;
  // TIER 3: LOW IMPACT FEATURES (Weight: 0.33)
  farm_size: number;
  land_value: number;
  net_income: number;
}

export interface FeatureImpact {
  feature: string;
  impact: number;
  value: number | string;
}

export interface ExplainabilityData {
  base_score: number;
  feature_impacts: FeatureImpact[];
}

export interface ScoreResult {
  farmer_id: string;
  default_probability: number;
  repayment_score: number;
  risk_category: string;
  recommended_loan_amount_kes: number;
  loan_term_months: number;
  interest_rate_annual: number;
  repayment_confidence: number;
  approval_decision: string;
  primary_risk_factors: FeatureImpact[];
  explainability?: ExplainabilityData;
}