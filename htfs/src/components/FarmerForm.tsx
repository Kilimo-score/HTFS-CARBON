'use client';

import { FarmerData } from '../types/farmer';
import { useState } from 'react';

interface FarmerFormProps {
  formData: FarmerData;
  loading: boolean;
  error: string | null;
  onInputChange: (field: keyof FarmerData, value: string | number) => void;
  isFullHeight?: boolean;
  onLoadSample?: (type: 'low' | 'medium' | 'high') => void;
  onSubmit?: () => void;
}

interface FieldValidation {
  min: number;
  max: number;
  description: string;
  example: string;
  tier: 'HIGH' | 'MEDIUM' | 'LOW';
}

export default function FarmerForm({
  formData,
  loading,
  error,
  onInputChange,
  isFullHeight = true,
  onLoadSample,
  onSubmit
}: FarmerFormProps) {
  const [fieldErrors, setFieldErrors] = useState<Partial<Record<keyof FarmerData, string>>>({});
  const [showTooltip, setShowTooltip] = useState<keyof FarmerData | null>(null);

  const inputBase =
    'w-full px-3 py-2 text-sm rounded-xl bg-[#fafafa] border border-gray-200 focus:outline-none focus:ring-2 focus:ring-[#007f6d] transition-all';
  const labelClass = 'block text-sm font-medium text-gray-700 mb-1';

  const validationRules: Record<keyof Omit<FarmerData, 'farmer_id'>, FieldValidation> = {
    bill_payment_consistency: { min: 0, max: 1, description: 'Percentage of months with utility bill payments via M-Pesa', example: '0.85', tier: 'HIGH' },
    farm_efficiency: { min: 0, max: 10, description: 'Farm productivity efficiency score', example: '6.8', tier: 'HIGH' },
    mpesa_average_balance: { min: 0, max: 500000, description: 'Average M-Pesa wallet balance over 6 months (KES)', example: '12,500', tier: 'HIGH' },
    sacco_score_institutional: { min: 300, max: 850, description: 'SACCO institutional credit score', example: '720', tier: 'MEDIUM' },
    ndvi: { min: -1, max: 1, description: 'Crop health index (NDVI)', example: '0.75', tier: 'MEDIUM' },
    drought_risk: { min: 0, max: 1, description: 'Drought risk probability', example: '0.25', tier: 'MEDIUM' },
    account_age_months: { min: 1, max: 120, description: 'Months since first M-Pesa account', example: '36', tier: 'MEDIUM' },
    farm_size: { min: 0.1, max: 50, description: 'Farm size (acres)', example: '4.2', tier: 'LOW' },
    land_value: { min: 10000, max: 5000000, description: 'Estimated land value per acre (KES)', example: '180,000', tier: 'LOW' },
    net_income: { min: 0, max: 1000000, description: 'Annual net farm income (KES)', example: '85,000', tier: 'LOW' },
  };

  const handleInputChange = (field: keyof FarmerData, value: string | number) => {
    onInputChange(field, value);
    if (fieldErrors[field]) setFieldErrors(prev => ({ ...prev, [field]: undefined }));
  };

  const fields: (keyof FarmerData)[] = [
    'bill_payment_consistency', 'farm_efficiency', 'mpesa_average_balance',
    'sacco_score_institutional', 'ndvi', 'drought_risk',
    'account_age_months', 'farm_size', 'land_value', 'net_income'
  ];

  const getTierColor = (tier: 'HIGH' | 'MEDIUM' | 'LOW') => ({
    HIGH: 'bg-red-100 text-red-700',
    MEDIUM: 'bg-orange-100 text-orange-700',
    LOW: 'bg-blue-100 text-blue-700',
  }[tier]);

  return (
    <div className={`bg-white rounded-3xl p-6 border border-gray-100 shadow-sm ${isFullHeight ? 'h-auto' : 'max-h-[70vh]'} flex flex-col`}>
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Farmer Information</h2>

      <div className="flex-1 flex flex-col gap-4 overflow-hidden">
        {/* Farmer ID */}
        <div>
          <label className={labelClass}>Farmer ID</label>
          <input
            type="text"
            value={formData.farmer_id}
            onChange={e => onInputChange('farmer_id', e.target.value)}
            className={inputBase}
            placeholder="Enter farmer ID"
          />
        </div>

        {/* Sample buttons */}
        {onLoadSample && (
          <div className="flex gap-2 flex-wrap">
            {[
              { type: 'low', color: 'bg-blue-600 hover:bg-blue-700', label: 'Low Risk' },
              { type: 'medium', color: 'bg-orange-600 hover:bg-orange-700', label: 'Medium Risk' },
              { type: 'high', color: 'bg-red-600 hover:bg-red-700', label: 'High Risk' },
            ].map(btn => (
              <button
                key={btn.type}
                onClick={() => onLoadSample(btn.type as 'low' | 'medium' | 'high')}
                className={`px-3 py-2 text-xs rounded-lg text-white transition-colors ${btn.color}`}
              >
                {btn.label} Sample
              </button>
            ))}
          </div>
        )}

        {/* Inputs grid */}
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-4 overflow-y-auto flex-1 pr-2">
          {fields.map(field => {
            const rules = validationRules[field as keyof typeof validationRules];
            const hasError = fieldErrors[field];
            const fieldLabel = field
              .replace(/_/g, ' ')
              .replace(/\b\w/g, l => l.toUpperCase());

            return (
              <div key={field} className="flex flex-col relative">
                <div className="flex items-center justify-between mb-1">
                  <label className={labelClass}>{fieldLabel}</label>
                  {rules && (
                    <div className="relative">
                      <button
                        onMouseEnter={() => setShowTooltip(field)}
                        onMouseLeave={() => setShowTooltip(null)}
                        className="text-gray-400 hover:text-gray-600 text-sm"
                      >
                        ?
                      </button>
                      {showTooltip === field && (
                        <div className="absolute z-10 bottom-full right-0 mb-2 w-64 p-3 bg-gray-900 text-white text-xs rounded-lg shadow-lg">
                          <div className={`inline-block px-2 py-1 rounded ${getTierColor(rules.tier)} text-[10px] font-semibold mb-2`}>
                            {rules.tier} IMPACT
                          </div>
                          <p className="mb-1">{rules.description}</p>
                          <p className="text-gray-300">Range: {rules.min} – {rules.max}</p>
                          <p className="text-gray-300">Example: {rules.example}</p>
                        </div>
                      )}
                    </div>
                  )}
                </div>

                <input
                  type="number"
                  value={formData[field] ?? ''}
                  onChange={e => handleInputChange(field, Number(e.target.value))}
                  className={`${inputBase} ${hasError ? 'border-red-300 bg-red-50' : ''}`}
                  placeholder={`${rules.min} - ${rules.max}`}
                />

                {hasError && <p className="text-red-600 text-xs mt-1">{hasError}</p>}
              </div>
            );
          })}
        </div>

        {/* Error display */}
        {error && (
          <div className="mt-3 p-2 bg-red-50 border border-red-200 text-red-700 rounded-md text-sm">
            {error}
          </div>
        )}

        {/* Submit button */}
        {onSubmit && (
          <div className="mt-4 flex justify-end">
            <button
              onClick={onSubmit}
              disabled={loading}
              className="bg-[#007f6d] text-white py-2 px-6 rounded-lg hover:bg-[#006857] disabled:opacity-50 transition-all font-medium text-sm"
            >
              {loading ? 'Scoring...' : 'Score Farmer'}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
