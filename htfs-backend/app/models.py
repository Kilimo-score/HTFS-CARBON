"""
HFTS Backend API - Pydantic Data Models
Defines request/response models with validation and explainability support
"""

from typing import List, Optional, Union, Dict, Any
from pydantic import BaseModel, Field, validator

class FarmerInput(BaseModel):
    """
    Input model for farmer profile data with upgraded weighted feature system
    """
    farmer_id: str = Field(
        ...,
        description="Unique farmer identifier",
        example="FARMER_00001"
    )
    
    # TIER 1: HIGH IMPACT FEATURES (Weight: 1.00)
    bill_payment_consistency: float = Field(
        ..., 
        ge=0.0, 
        le=1.0,
        description="Percentage of months with utility bill payments via M-Pesa",
        example=0.85
    )
    
    farm_efficiency: float = Field(
        ..., 
        ge=0.0, 
        le=10.0,
        description="Farm productivity efficiency score (yield per acre normalized)",
        example=6.8
    )
    
    mpesa_average_balance: float = Field(
        ..., 
        ge=0.0, 
        le=500000.0,
        description="Average M-Pesa wallet balance over 6 months (KES)",
        example=12500.50
    )
    
    # TIER 2: MEDIUM IMPACT FEATURES (Weight: 0.67)
    sacco_score_institutional: float = Field(
        ..., 
        ge=300.0, 
        le=850.0,
        description="SACCO institutional credit score (similar to FICO scale)",
        example=720.0
    )
    
    ndvi: float = Field(
        ..., 
        ge=-1.0, 
        le=1.0,
        description="Normalized Difference Vegetation Index (satellite crop health)",
        example=0.75
    )
    
    drought_risk: float = Field(
        ..., 
        ge=0.0, 
        le=1.0,
        description="Drought risk probability for farm location (0=low, 1=high)",
        example=0.25
    )
    
    account_age_months: int = Field(
        ..., 
        ge=1, 
        le=120,
        description="Months since first M-Pesa account creation",
        example=36
    )
    
    # TIER 3: LOW IMPACT FEATURES (Weight: 0.33)
    farm_size: float = Field(
        ..., 
        ge=0.1, 
        le=50.0,
        description="Farm size in acres (satellite verified)",
        example=4.2
    )
    
    land_value: float = Field(
        ..., 
        ge=10000.0, 
        le=5000000.0,
        description="Estimated land value in KES (per acre basis)",
        example=180000.0
    )
    
    net_income: float = Field(
        ..., 
        ge=0.0, 
        le=1000000.0,
        description="Annual net farm income in KES (estimated from sales data)",
        example=85000.0
    )

    class Config:
        json_schema_extra = {
            "example": {
                "farmer_id": "FARMER_00001",
                "bill_payment_consistency": 0.85,
                "farm_efficiency": 6.8,
                "mpesa_average_balance": 12500.50,
                "sacco_score_institutional": 720.0,
                "ndvi": 0.75,
                "drought_risk": 0.25,
                "account_age_months": 36,
                "farm_size": 4.2,
                "land_value": 180000.0,
                "net_income": 85000.0
            }
        }

class FeatureImpact(BaseModel):
    """
    Model for individual feature contributions to trust score (SHAP values)
    """
    feature: str = Field(
        ...,
        description="Feature name",
        example="farm_size_hectares"
    )
    
    impact: float = Field(
        ...,
        description="SHAP value - positive increases score, negative decreases",
        example=0.12
    )
    
    value: Union[float, str, int] = Field(
        ...,
        description="Actual feature value for this farmer",
        example=5.2
    )

    class Config:
        json_schema_extra = {
            "example": {
                "feature": "farm_size_hectares",
                "impact": 0.12,
                "value": 5.2
            }
        }

class ExplainabilityResponse(BaseModel):
    """
    Model for SHAP-based explainability data
    """
    base_score: float = Field(
        ...,
        description="Average baseline score from training data",
        example=0.65
    )
    
    feature_impacts: List[FeatureImpact] = Field(
        ...,
        description="Individual feature contributions to the final score"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "base_score": 0.65,
                "feature_impacts": [
                    {
                        "feature": "farm_size_hectares",
                        "impact": 0.12,
                        "value": 5.2
                    },
                    {
                        "feature": "is_in_cooperative",
                        "impact": 0.08,
                        "value": 1
                    },
                    {
                        "feature": "county_avg_yield_for_crop",
                        "impact": 0.05,
                        "value": 2.8
                    }
                ]
            }
        }

class TrustScoreResponse(BaseModel):
    """
    Response model for comprehensive farmer credit assessment with multiple outputs
    """
    farmer_id: str = Field(
        ...,
        description="Farmer identifier",
        example="FARMER_00001"
    )
    
    default_probability: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Probability farmer defaults on loan",
        example=0.15
    )
    
    repayment_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Likelihood of full repayment (1 - default_probability)",
        example=0.85
    )
    
    risk_category: str = Field(
        ...,
        description="Risk tier classification",
        example="LOW_RISK"
    )
    
    recommended_loan_amount_kes: int = Field(
        ...,
        ge=1000,
        le=100000,
        description="Suggested loan size in KES",
        example=25000
    )
    
    loan_term_months: int = Field(
        ...,
        ge=1,
        le=12,
        description="Recommended loan duration in months",
        example=6
    )
    
    interest_rate_annual: float = Field(
        ...,
        ge=10.0,
        le=35.0,
        description="Risk-adjusted annual interest rate (%)",
        example=15.0
    )
    
    repayment_confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Model confidence in prediction",
        example=0.88
    )
    
    primary_risk_factors: List[FeatureImpact] = Field(
        ...,
        description="Top risk/strength factors",
        example=[{"feature": "stable_income", "impact": -0.1, "value": 1}, {"feature": "cooperative_member", "impact": -0.05, "value": 1}]
    )
    
    approval_decision: str = Field(
        ...,
        description="Final loan decision",
        example="APPROVED"
    )
    
    explainability: Optional[ExplainabilityResponse] = Field(
        None,
        description="SHAP-based feature impact explanations"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "farmer_id": "FARMER_00001",
                "default_probability": 0.15,
                "repayment_score": 0.85,
                "risk_category": "LOW_RISK",
                "recommended_loan_amount_kes": 25000,
                "loan_term_months": 6,
                "interest_rate_annual": 15.0,
                "repayment_confidence": 0.88,
                "primary_risk_factors": ["stable_income", "cooperative_member"],
                "approval_decision": "APPROVED",
                "explainability": {
                    "base_score": 0.65,
                    "feature_impacts": [
                        {
                            "feature": "mpesa_avg_balance",
                            "impact": 0.12,
                            "value": 8500.50
                        }
                    ]
                }
            }
        }

class BatchFarmerInput(BaseModel):
    """
    Input model for batch farmer processing
    """
    farmers: List[Dict[str, Union[FarmerInput, str]]] = Field(
        ...,
        description="List of farmers with optional IDs and profile data",
        max_items=1000
    )

    class Config:
        json_schema_extra = {
            "example": {
                "farmers": [
                    {
                        "farmer_id": "FARMER_001",
                        "profile": {
                            "farm_size_hectares": 5.2,
                            "is_in_cooperative": 1,
                            "county_avg_yield_for_crop": 2.8,
                            "county_avg_rainfall": 850.5,
                            "drought_alert_in_county": 0,
                            "simulated_ndvi_score": 0.75
                        }
                    },
                    {
                        "farmer_id": "FARMER_002",
                        "profile": {
                            "farm_size_hectares": 2.1,
                            "is_in_cooperative": 0,
                            "county_avg_yield_for_crop": 1.9,
                            "county_avg_rainfall": 650.0,
                            "drought_alert_in_county": 1,
                            "simulated_ndvi_score": 0.45
                        }
                    }
                ]
            }
        }

class BatchSummaryStats(BaseModel):
    """
    Summary statistics for batch processing results
    """
    total_farmers: int = Field(..., description="Total number of farmers processed")
    high_trust_count: int = Field(..., description="Number of high-trust farmers")
    medium_trust_count: int = Field(..., description="Number of medium-trust farmers")
    build_trust_count: int = Field(..., description="Number of build-trust farmers")
    approval_rate: float = Field(..., description="Overall approval rate (0-1)")
    average_trust_score: float = Field(..., description="Average trust score")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total_farmers": 100,
                "high_trust_count": 25,
                "medium_trust_count": 45,
                "build_trust_count": 30,
                "approval_rate": 0.70,
                "average_trust_score": 0.68
            }
        }

class BatchScoreResponse(BaseModel):
    """
    Response model for batch farmer scoring
    """
    results: List[TrustScoreResponse] = Field(
        ...,
        description="Individual scoring results for each farmer"
    )
    
    summary: BatchSummaryStats = Field(
        ...,
        description="Summary statistics for the batch"
    )
    
    errors: Optional[List[Dict[str, str]]] = Field(
        None,
        description="Validation errors for individual farmers"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "results": [
                    {
                        "farmer_id": "FARMER_001",
                        "trust_score": 0.87,
                        "trust_level": "High Trust",
                        "loan_decision": "Auto-approve Tier 1"
                    }
                ],
                "summary": {
                    "total_farmers": 2,
                    "high_trust_count": 1,
                    "medium_trust_count": 1,
                    "build_trust_count": 0,
                    "approval_rate": 1.0,
                    "average_trust_score": 0.75
                },
                "errors": []
            }
        }



class HealthResponse(BaseModel):
    """
    Response model for system health check
    """
    status: str = Field(..., description="Overall system status", example="healthy")
    service: str = Field(..., description="Service name", example="HFTS Backend API")
    model_status: str = Field(..., description="ML model status", example="loaded")
    model_path: Optional[str] = Field(None, description="Path to model file")
    features_available: Optional[List[str]] = Field(None, description="Available model features")
    last_model_load: Optional[str] = Field(None, description="Last model load timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "service": "HFTS Backend API",
                "model_status": "loaded",
                "model_path": "models/hfts_model.pkl",
                "features_available": [
                    "farm_size_hectares",
                    "is_in_cooperative",
                    "county_avg_yield_for_crop",
                    "county_avg_rainfall",
                    "drought_alert_in_county",
                    "simulated_ndvi_score"
                ],
                "last_model_load": "2024-01-15T10:30:00Z"
            }
        }


