'use client';

import { useState } from 'react';
import { Info } from 'lucide-react';

interface TechnicalSpec {
  field: string;
  label: string;
  min: number;
  max: number;
  description: string;
  technicalDetails: string;
  dataSource: string;
  modelWeight: number;
  example: string;
  tier: 'HIGH' | 'MEDIUM' | 'LOW';
  statisticalRange: string;
  businessLogic: string;
}

const technicalSpecs: TechnicalSpec[] = [
  // TIER 1: HIGH IMPACT FEATURES (Weight: 1.00)
  {
    field: 'bill_payment_consistency',
    label: 'Bill Payment Consistency',
    min: 0.0,
    max: 1.0,
    description: 'Ratio of successful utility bill payments via M-Pesa over observation period',
    technicalDetails: 'Calculated as (successful_payments / total_payment_opportunities) over rolling 12-month window. Uses M-Pesa transaction logs with bill payment category filtering.',
    dataSource: 'M-Pesa API transaction history, utility company payment confirmations',
    modelWeight: 1.00,
    example: '0.85 = 85% payment consistency (10/12 months paid on time)',
    tier: 'HIGH',
    statisticalRange: 'Training data: μ=0.663, σ=0.234, range=[0.101, 0.980]',
    businessLogic: 'Strong predictor of financial discipline and cash flow stability. Correlates with loan repayment behavior (r=0.73).'
  },
  {
    field: 'farm_efficiency',
    label: 'Farm Efficiency Score',
    min: 0.0,
    max: 10.0,
    description: 'Normalized agricultural productivity metric based on yield per acre relative to regional benchmarks',
    technicalDetails: 'Composite score: (actual_yield / regional_avg_yield) × (input_efficiency_ratio) × (seasonal_adjustment_factor). Normalized to 0-10 scale using z-score transformation.',
    dataSource: 'Satellite imagery (NDVI time series), agricultural extension records, input purchase data',
    modelWeight: 1.00,
    example: '6.8 = 68% above regional average productivity',
    tier: 'HIGH',
    statisticalRange: 'Training data: μ=5.12, σ=2.18, range=[1.000, 9.357]',
    businessLogic: 'Indicates farming competence and income generation potential. Higher efficiency = more predictable income streams.'
  },
  {
    field: 'mpesa_average_balance',
    label: 'M-Pesa Average Balance',
    min: 0.0,
    max: 500000.0,
    description: 'Mean daily M-Pesa wallet balance over 6-month observation period (KES)',
    technicalDetails: 'Daily balance snapshots aggregated using exponentially weighted moving average (α=0.1) to reduce volatility. Excludes transaction days to capture true liquidity.',
    dataSource: 'M-Pesa wallet API, daily balance queries',
    modelWeight: 1.00,
    example: '12,500 KES = Consistent liquidity buffer for operations',
    tier: 'HIGH',
    statisticalRange: 'Training data: μ=15,247, σ=12,891, range=[500, 45,000]',
    businessLogic: 'Proxy for working capital and financial resilience. Higher balances indicate ability to handle payment obligations.'
  },
  
  // TIER 2: MEDIUM IMPACT FEATURES (Weight: 0.67)
  {
    field: 'sacco_score_institutional',
    label: 'SACCO Institutional Score',
    min: 300.0,
    max: 850.0,
    description: 'Standardized credit score from SACCO (Savings and Credit Cooperative) institutions',
    technicalDetails: 'FICO-equivalent scoring model: payment_history(35%) + credit_utilization(30%) + credit_length(15%) + credit_mix(10%) + new_credit(10%). Updated monthly.',
    dataSource: 'SACCO credit bureaus, Kenya Credit Reference Bureau (CRB)',
    modelWeight: 0.67,
    example: '720 = Good credit standing, eligible for standard rates',
    tier: 'MEDIUM',
    statisticalRange: 'Training data: μ=592, σ=156, range=[300, 846]',
    businessLogic: 'Established credit behavior predictor. Weighted lower due to limited SACCO penetration in rural areas.'
  },
  {
    field: 'ndvi',
    label: 'NDVI (Crop Health Index)',
    min: -1.0,
    max: 1.0,
    description: 'Normalized Difference Vegetation Index from satellite imagery indicating crop health',
    technicalDetails: 'NDVI = (NIR - Red) / (NIR + Red) using Sentinel-2 imagery. 16-day composite during peak growing season. Cloud-masked and atmospherically corrected.',
    dataSource: 'Sentinel-2 satellite imagery, Google Earth Engine processing',
    modelWeight: 0.67,
    example: '0.75 = Healthy, dense vegetation (good crop prospects)',
    tier: 'MEDIUM',
    statisticalRange: 'Training data: μ=0.565, σ=0.287, range=[-0.100, 0.950]',
    businessLogic: 'Real-time crop health indicator. Correlates with harvest income potential and seasonal cash flow.'
  },
  {
    field: 'drought_risk',
    label: 'Drought Risk Probability',
    min: 0.0,
    max: 1.0,
    description: 'Probabilistic drought risk assessment for farm location based on meteorological models',
    technicalDetails: 'Ensemble model combining: SPI (Standardized Precipitation Index), soil moisture data, temperature anomalies, and historical drought patterns. 6-month forward-looking probability.',
    dataSource: 'Kenya Meteorological Department, CHIRPS precipitation data, MODIS soil moisture',
    modelWeight: 0.67,
    example: '0.25 = 25% probability of drought conditions in next 6 months',
    tier: 'MEDIUM',
    statisticalRange: 'Training data: μ=0.389, σ=0.241, range=[0.059, 0.900]',
    businessLogic: 'Climate risk factor affecting income stability. Higher drought risk = higher default probability.'
  },
  {
    field: 'account_age_months',
    label: 'M-Pesa Account Age',
    min: 1,
    max: 120,
    description: 'Months since first M-Pesa account registration',
    technicalDetails: 'Calculated from account creation timestamp to current date. Proxy for financial system integration and digital literacy.',
    dataSource: 'M-Pesa user registration database',
    modelWeight: 0.67,
    example: '36 months = 3 years of mobile money experience',
    tier: 'MEDIUM',
    statisticalRange: 'Training data: μ=33.2, σ=24.7, range=[3, 120]',
    businessLogic: 'Longer account history indicates financial stability and system familiarity. Reduces operational risk.'
  },
  
  // TIER 3: LOW IMPACT FEATURES (Weight: 0.33)
  {
    field: 'farm_size',
    label: 'Farm Size (Acres)',
    min: 0.1,
    max: 50.0,
    description: 'Total cultivated area in acres, verified through satellite imagery',
    technicalDetails: 'Polygon area calculation from high-resolution satellite imagery (WorldView, Sentinel-2). Machine learning boundary detection with manual verification.',
    dataSource: 'Satellite imagery analysis, GPS field surveys',
    modelWeight: 0.33,
    example: '4.2 acres = Typical smallholder farm size in Kenya',
    tier: 'LOW',
    statisticalRange: 'Training data: μ=3.8, σ=2.9, range=[0.2, 12.0]',
    businessLogic: 'Larger farms may have higher income potential but also higher operational complexity. Weak correlation with repayment.'
  },
  {
    field: 'land_value',
    label: 'Estimated Land Value',
    min: 10000.0,
    max: 5000000.0,
    description: 'Estimated market value of farmland in KES based on location and soil quality',
    technicalDetails: 'Hedonic pricing model using: soil_quality_index × location_premium × market_comparables × infrastructure_access_score. Updated quarterly.',
    dataSource: 'Land registry records, soil surveys, market transaction data',
    modelWeight: 0.33,
    example: '180,000 KES per acre = Moderate value agricultural land',
    tier: 'LOW',
    statisticalRange: 'Training data: μ=187,432, σ=145,678, range=[15,000, 800,000]',
    businessLogic: 'Collateral value indicator but limited liquidity in rural land markets. Secondary importance for unsecured lending.'
  },
  {
    field: 'net_income',
    label: 'Annual Net Farm Income',
    min: 0.0,
    max: 1000000.0,
    description: 'Estimated annual net income from farming activities in KES',
    technicalDetails: 'Calculated as: (crop_sales + livestock_sales) - (input_costs + labor_costs + equipment_costs). Uses M-Pesa transaction categorization and agricultural extension estimates.',
    dataSource: 'M-Pesa transaction analysis, agricultural extension officer reports, market price data',
    modelWeight: 0.33,
    example: '85,000 KES annually = Sustainable smallholder income',
    tier: 'LOW',
    statisticalRange: 'Training data: μ=78,945, σ=67,234, range=[8,000, 350,000]',
    businessLogic: 'Income level indicator but highly seasonal and variable. Cash flow timing more important than absolute income.'
  }
];

export default function ValidationGuide() {
  const [isOpen, setIsOpen] = useState(false);

  const getTierColor = (tier: 'HIGH' | 'MEDIUM' | 'LOW') => {
    switch (tier) {
      case 'HIGH': return 'text-red-700 bg-red-100 border-red-300';
      case 'MEDIUM': return 'text-orange-700 bg-orange-100 border-orange-300';
      case 'LOW': return 'text-blue-700 bg-blue-100 border-blue-300';
    }
  };

  const formatNumber = (num: number) => {
    if (num >= 1000000) {
      return (num / 1000000).toFixed(1) + 'M';
    }
    if (num >= 1000) {
      return num.toLocaleString();
    }
    return num.toString();
  };

  return (
    <div className="relative">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="p-2 text-white hover:text-gray-300 transition-colors"
        title="Technical Documentation"
      >
        <Info size={20} />
      </button>

      {isOpen && (
        <div className="absolute top-full right-0 mt-2 w-[800px] max-h-[600px] overflow-y-auto bg-white border border-gray-200 rounded-lg shadow-xl z-50">
          <div className="p-6">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-lg font-bold !text-gray-900">HFTS Technical Specification</h3>
                <p className="text-sm !text-gray-600">LightGBM Regression Model v5.0.0 - Feature Documentation</p>
              </div>
              <button
                onClick={() => setIsOpen(false)}
                className="!text-gray-400 hover:!text-gray-600"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="mb-6 p-4 bg-gray-50 rounded-lg">
              <h4 className="font-semibold !text-gray-800 mb-2">Model Architecture</h4>
              <div className="grid grid-cols-2 gap-4 text-sm !text-gray-700">
                <div>
                  <strong className="!text-gray-900">Algorithm:</strong> LightGBM Gradient Boosting<br/>
                  <strong className="!text-gray-900">Objective:</strong> Regression (continuous default probability)<br/>
                  <strong className="!text-gray-900">Features:</strong> 10 engineered features<br/>
                  <strong className="!text-gray-900">Training Samples:</strong> 7,028 farmers
                </div>
                <div>
                  <strong className="!text-gray-900">Performance:</strong> R² = 0.990, RMSE = 0.023<br/>
                  <strong className="!text-gray-900">Prediction Range:</strong> 10.5% - 83.8% default probability<br/>
                  <strong className="!text-gray-900">Decision Thresholds:</strong> &lt;25% APPROVED, 25-50% MANUAL_REVIEW, &gt;50% DENIED<br/>
                  <strong className="!text-gray-900">Explainability:</strong> SHAP TreeExplainer
                </div>
              </div>
            </div>

            <div className="space-y-4">
              {technicalSpecs.map((spec) => (
                <div key={spec.field} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center gap-3 mb-3">
                    <span className="font-semibold !text-gray-900">{spec.label}</span>
                    <span className={`px-2 py-1 text-xs font-medium rounded border ${getTierColor(spec.tier)}`}>
                      {spec.tier} IMPACT (Weight: {spec.modelWeight})
                    </span>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <div className="mb-2">
                        <strong className="!text-gray-700">Range:</strong> <span className="!text-gray-800">{formatNumber(spec.min)} - {formatNumber(spec.max)}</span>
                      </div>
                      <div className="mb-2">
                        <strong className="!text-gray-700">Description:</strong><br/>
                        <span className="!text-gray-600">{spec.description}</span>
                      </div>
                      <div className="mb-2">
                        <strong className="!text-gray-700">Example:</strong><br/>
                        <span className="!text-green-700 font-mono">{spec.example}</span>
                      </div>
                    </div>
                    <div>
                      <div className="mb-2">
                        <strong className="!text-gray-700">Technical Implementation:</strong><br/>
                        <span className="!text-gray-600 text-xs">{spec.technicalDetails}</span>
                      </div>
                      <div className="mb-2">
                        <strong className="!text-gray-700">Data Source:</strong><br/>
                        <span className="!text-blue-600 text-xs">{spec.dataSource}</span>
                      </div>
                    </div>
                  </div>
                  
                  <div className="mt-3 pt-3 border-t border-gray-100">
                    <div className="grid grid-cols-2 gap-4 text-xs">
                      <div>
                        <strong className="!text-gray-700">Statistical Distribution:</strong><br/>
                        <span className="!text-gray-600 font-mono">{spec.statisticalRange}</span>
                      </div>
                      <div>
                        <strong className="!text-gray-700">Business Logic:</strong><br/>
                        <span className="!text-gray-600">{spec.businessLogic}</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="mt-6 p-4 bg-blue-50 rounded-lg">
              <h4 className="font-semibold !text-blue-900 mb-2">Feature Engineering Pipeline</h4>
              <div className="text-sm !text-blue-800 space-y-1">
                <div><strong className="!text-blue-900">1. Data Collection:</strong> Multi-source ingestion (M-Pesa API, satellite imagery, credit bureaus)</div>
                <div><strong className="!text-blue-900">2. Preprocessing:</strong> Missing value imputation, outlier detection (IQR method), normalization</div>
                <div><strong className="!text-blue-900">3. Feature Engineering:</strong> Temporal aggregation, geospatial analysis, composite scoring</div>
                <div><strong className="!text-blue-900">4. Model Training:</strong> LightGBM with early stopping, cross-validation, hyperparameter tuning</div>
                <div><strong className="!text-blue-900">5. Explainability:</strong> SHAP values for feature importance and individual predictions</div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}