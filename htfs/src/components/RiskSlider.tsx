'use client';

import { FarmerData } from '../types/farmer';
import { getExpectedResult } from '../constants/sliderCalibration';

interface RiskSliderProps {
  onRiskChange: (riskLevel: number, farmerData: FarmerData) => void;
  currentRisk: number;
}

export default function RiskSlider({ onRiskChange, currentRisk }: RiskSliderProps) {
  const generateFarmerFromRisk = (riskLevel: number): FarmerData => {
    const risk = riskLevel / 100;
    const interpolate = (low: number, high: number) => low + (high - low) * risk;

    return {
      farmer_id: `DEMO_${Math.round(riskLevel)}`,
      bill_payment_consistency: Number(interpolate(0.95, 0.25).toFixed(3)),
      farm_efficiency: Number(interpolate(8.5, 2.0).toFixed(1)),
      mpesa_average_balance: Math.round(interpolate(35000, 1500)),
      sacco_score_institutional: Math.round(interpolate(800, 350)),
      ndvi: Number(interpolate(0.85, 0.15).toFixed(3)),
      drought_risk: Number(interpolate(0.10, 0.85).toFixed(3)),
      account_age_months: Math.round(interpolate(60, 6)),
      farm_size: Number(interpolate(8.0, 0.8).toFixed(1)),
      land_value: Math.round(interpolate(400000, 30000)),
      net_income: Math.round(interpolate(200000, 15000)),
    };
  };

  const handleSliderChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const riskLevel = parseInt(e.target.value);
    const farmerData = generateFarmerFromRisk(riskLevel);
    onRiskChange(riskLevel, farmerData);
  };

  const expected = getExpectedResult(currentRisk);

  const getDecisionColor = (decision: string) => {
    switch (decision) {
      case 'APPROVED': return 'text-green-600';
      case 'MANUAL_REVIEW': return 'text-yellow-600';
      case 'DENIED': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  return (
    <div className="w-full max-w-md mx-auto py-2">
      <style jsx>{`
        input[type="range"] {
          -webkit-appearance: none;
          appearance: none;
          height: 6px;
          border-radius: 8px;
          background: linear-gradient(to right, 
            #10b981 0%, 
            #3b82f6 30%, 
            #eab308 50%, 
            #f97316 70%, 
            #ef4444 100%);
          outline: none;
          cursor: pointer;
        }

        input[type="range"]::-webkit-slider-thumb {
          -webkit-appearance: none;
          appearance: none;
          width: 16px;
          height: 16px;
          border-radius: 50%;
          background: #ffffff;
          border: 2px solid #004643;
          box-shadow: 0 0 2px rgba(0, 0, 0, 0.2);
          transition: transform 0.15s ease;
        }

        input[type="range"]::-webkit-slider-thumb:hover {
          transform: scale(1.1);
        }

        input[type="range"]::-moz-range-thumb {
          width: 16px;
          height: 16px;
          border-radius: 50%;
          background: #ffffff;
          border: 2px solid #004643;
          box-shadow: 0 0 2px rgba(0, 0, 0, 0.2);
          transition: transform 0.15s ease;
        }

        input[type="range"]::-moz-range-thumb:hover {
          transform: scale(1.1);
        }
      `}</style>

      <input
        type="range"
        min="0"
        max="100"
        value={currentRisk}
        onChange={handleSliderChange}
        className="w-full mb-3"
      />

      <div className="flex justify-between text-xs text-gray-400 mb-2">
        <span>Low</span>
        <span>Medium</span>
        <span>High</span>
      </div>

      <div className="text-center text-sm text-gray-600">
        <span className="font-medium">{currentRisk}%</span> → 
        <span className="font-medium"> {expected.expected_default_pct.toFixed(1)}%</span> default, 
        <span className={`font-medium ${getDecisionColor(expected.expected_decision)}`}>
          {' '}{expected.expected_decision}
        </span>
      </div>
    </div>
  );
}
