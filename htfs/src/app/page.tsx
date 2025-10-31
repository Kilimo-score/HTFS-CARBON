'use client';

import { useState } from 'react';
import { FarmerData, ScoreResult } from '../types/farmer';
import {
  Header,
  FarmerForm,
  ScoreResult as ScoreResultComponent
} from '../components';
import RiskSlider from '../components/RiskSlider';
import RiskPills from '../components/RiskPills';

export default function Home() {
  const [formData, setFormData] = useState<FarmerData>({
    farmer_id: '',
    // TIER 1: HIGH IMPACT FEATURES
    bill_payment_consistency: 0.7,
    farm_efficiency: 5.8,
    mpesa_average_balance: 8500,
    // TIER 2: MEDIUM IMPACT FEATURES
    sacco_score_institutional: 650,
    ndvi: 0.65,
    drought_risk: 0.35,
    account_age_months: 24,
    // TIER 3: LOW IMPACT FEATURES
    farm_size: 3.2,
    land_value: 150000,
    net_income: 75000
  });

  const [result, setResult] = useState<ScoreResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showSlider, setShowSlider] = useState(false);
  const [currentRisk, setCurrentRisk] = useState(50);

  const handleInputChange = (field: keyof FarmerData, value: string | number) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSubmit = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('http://localhost:8000/api/v1/score', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      if (!response.ok) {
        if (response.status === 422) {
          // Handle validation errors
          const errorData = await response.json();
          if (errorData.detail && Array.isArray(errorData.detail)) {
            const validationErrors = errorData.detail
              .map((err: any) => `${err.loc?.join('.')}: ${err.msg}`)
              .join(', ');
            throw new Error(`Validation Error: ${validationErrors}`);
          } else {
            throw new Error('Please check your input values. Some fields may be outside the valid ranges.');
          }
        } else if (response.status === 503) {
          throw new Error('Scoring service is temporarily unavailable. Please try again later.');
        } else {
          throw new Error(`Server error (${response.status}). Please try again.`);
        }
      }

      const scoreResult = await response.json();
      setResult(scoreResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const loadSampleData = (type: 'low' | 'medium' | 'high' | 'very-low' | 'very-high') => {
    const samples = {
      'very-low': {
        farmer_id: 'VERY_LOW_RISK_FARMER',
        bill_payment_consistency: 0.98,
        farm_efficiency: 9.2,
        mpesa_average_balance: 40000,
        sacco_score_institutional: 820,
        ndvi: 0.92,
        drought_risk: 0.08,
        account_age_months: 72,
        farm_size: 8.5,
        land_value: 450000,
        net_income: 250000
      },
      low: {
        farmer_id: 'LOW_RISK_FARMER',
        bill_payment_consistency: 0.88,
        farm_efficiency: 7.8,
        mpesa_average_balance: 28000,
        sacco_score_institutional: 750,
        ndvi: 0.78,
        drought_risk: 0.18,
        account_age_months: 48,
        farm_size: 6.2,
        land_value: 320000,
        net_income: 180000
      },
      medium: {
        farmer_id: 'MEDIUM_RISK_FARMER',
        bill_payment_consistency: 0.65,
        farm_efficiency: 5.2,
        mpesa_average_balance: 12000,
        sacco_score_institutional: 620,
        ndvi: 0.58,
        drought_risk: 0.42,
        account_age_months: 28,
        farm_size: 3.8,
        land_value: 180000,
        net_income: 85000
      },
      high: {
        farmer_id: 'HIGH_RISK_FARMER',
        bill_payment_consistency: 0.42,
        farm_efficiency: 3.8,
        mpesa_average_balance: 5500,
        sacco_score_institutional: 480,
        ndvi: 0.38,
        drought_risk: 0.68,
        account_age_months: 15,
        farm_size: 2.2,
        land_value: 95000,
        net_income: 45000
      },
      'very-high': {
        farmer_id: 'VERY_HIGH_RISK_FARMER',
        bill_payment_consistency: 0.28,
        farm_efficiency: 2.2,
        mpesa_average_balance: 2200,
        sacco_score_institutional: 380,
        ndvi: 0.22,
        drought_risk: 0.82,
        account_age_months: 8,
        farm_size: 1.2,
        land_value: 45000,
        net_income: 22000
      }
    };
    setFormData(samples[type]);
    setResult(null);
  };

  const handleNewTest = () => {
    setResult(null);
    setError(null);
    setShowSlider(false);
    setFormData({
      farmer_id: '',
      bill_payment_consistency: 0.7,
      farm_efficiency: 5.8,
      mpesa_average_balance: 8500,
      sacco_score_institutional: 650,
      ndvi: 0.65,
      drought_risk: 0.35,
      account_age_months: 24,
      farm_size: 3.2,
      land_value: 150000,
      net_income: 75000
    });
  };

  const handleRiskChange = (riskLevel: number, farmerData: FarmerData) => {
    setCurrentRisk(riskLevel);
    setFormData(farmerData);
    setResult(null); // Clear result, don't auto-score
    setError(null);
  };

  return (
    <div className="h-screen overflow-hidden">
      <Header 
        onNewTest={handleNewTest} 
        showSlider={showSlider}
        onToggleSlider={() => setShowSlider(!showSlider)}
      />

      {/* Page Section with Background */}
      <div className="flex-1 flex flex-col overflow-hidden">
        <main className="flex-1 px-2 py-2 overflow-hidden">
          {!result && (
            <div className="mb-2 space-y-2">

              {showSlider ? (
                <RiskSlider 
                  onRiskChange={handleRiskChange}
                  currentRisk={currentRisk}
                />
              ) : (
                <RiskPills onLoadSample={loadSampleData} />
              )}
            </div>
          )}
          <div className={`${result ? 'h-full' : 'flex-1'} transition-all duration-500 ${result ? 'grid grid-cols-2 gap-2 items-start' : 'flex justify-center items-center'}`}>
            <div className={`transition-all duration-500 ${result ? 'w-full' : 'w-full max-w-4xl'}`}>
              <FarmerForm
                formData={formData}
                loading={loading}
                error={error}
                onInputChange={handleInputChange}
                isFullHeight={!!result}
                onLoadSample={undefined}
                onSubmit={!result ? handleSubmit : undefined}
              />
            </div>

            {result && (
              <div className="animate-in slide-in-from-right duration-500">
                <ScoreResultComponent result={result} farmerData={formData} />
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
