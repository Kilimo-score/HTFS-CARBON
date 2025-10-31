'use client';

import { useState } from 'react';
import { ScoreResult as ScoreResultType, FarmerData } from '../types/farmer';
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from 'recharts';
import DebugView from './DebugView';

interface ScoreResultProps {
  result: ScoreResultType;
  farmerData: FarmerData;
}

export default function ScoreResult({ result, farmerData }: ScoreResultProps) {
  const [showDebug, setShowDebug] = useState(false);
  const [isGeneratingReport, setIsGeneratingReport] = useState(false);

  const handleDownloadReport = async () => {
    setIsGeneratingReport(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/generate-report', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(farmerData),
      });

      if (!response.ok) {
        throw new Error('Failed to generate report');
      }

      const reportData = await response.json();
      
      if (reportData.success) {
        // Download the PDF
        const downloadUrl = `http://localhost:8000${reportData.download_url}`;
        const link = document.createElement('a');
        link.href = downloadUrl;
        link.download = reportData.filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
      } else {
        alert('Failed to generate report: ' + reportData.message);
      }
    } catch (error) {
      console.error('Error generating report:', error);
      alert('Failed to generate report. Please try again.');
    } finally {
      setIsGeneratingReport(false);
    }
  };
  // Normalize farmer data for radar chart (0-100 scale)
  const normalizeValue = (value: number, min: number, max: number): number => {
    if (max === min) return 50; // Avoid division by zero
    const normalized = ((value - min) / (max - min)) * 100;
    return Math.min(100, Math.max(0, normalized));
  };

  // Helper function to safely calculate scores
  const safeScore = (value: number | undefined, min: number, max: number, isInverse = false): number => {
    const safeValue = value ?? 0;
    let score = normalizeValue(safeValue, min, max);
    if (isInverse) score = 100 - score;
    return Math.round(Math.max(0, Math.min(100, score)));
  };

  const radarData = [
    {
      factor: 'Payment Consistency',
      score: safeScore(farmerData.bill_payment_consistency, 0, 1),
      fullMark: 100,
    },
    {
      factor: 'Farm Efficiency',
      score: safeScore(farmerData.farm_efficiency, 0, 10),
      fullMark: 100,
    },
    {
      factor: 'Financial Stability',
      score: safeScore(farmerData.mpesa_average_balance, 0, 50000),
      fullMark: 100,
    },
    {
      factor: 'Credit Score',
      score: safeScore(farmerData.sacco_score_institutional, 300, 850),
      fullMark: 100,
    },
    {
      factor: 'Crop Health',
      score: safeScore(farmerData.ndvi, -1, 1),
      fullMark: 100,
    },
    {
      factor: 'Climate Resilience',
      score: safeScore(farmerData.drought_risk, 0, 1, true), // Inverse: lower risk is better
      fullMark: 100,
    },
    {
      factor: 'Account Maturity',
      score: safeScore(farmerData.account_age_months, 0, 120),
      fullMark: 100,
    },
    {
      factor: 'Farm Scale',
      score: safeScore(farmerData.farm_size, 0, 50),
      fullMark: 100,
    },
  ];

  return (
    <div className="bg-white rounded-lg p-4 shadow-sm h-auto max-h-[88vh] flex flex-col">
      <div className="flex justify-between items-center mb-4 flex-shrink-0">
        <h3 className="text-xl font-bold text-[#004643]">Loan Decision</h3>
        <div className="flex items-center gap-3">
          <button
            onClick={handleDownloadReport}
            disabled={isGeneratingReport}
            className="flex items-center gap-1 px-3 py-1.5 bg-[#004643] text-white text-xs font-medium rounded-md hover:bg-[#003a37] disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {isGeneratingReport ? (
              <>
                <svg className="w-3 h-3 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Generating...
              </>
            ) : (
              <>
                <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                PDF
              </>
            )}
          </button>
          <div className="flex items-center gap-2">
            <span className={`text-xs font-medium transition-colors ${!showDebug ? 'text-[#004643]' : 'text-gray-500'}`}>
              Normal
            </span>
            <button
              onClick={() => setShowDebug(!showDebug)}
              className={`relative inline-flex h-5 w-9 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-[#004643] focus:ring-offset-2 ${
                showDebug ? 'bg-[#004643]' : 'bg-gray-200'
              }`}
            >
              <span
                className={`inline-block h-3 w-3 transform rounded-full bg-white transition-transform ${
                  showDebug ? 'translate-x-5' : 'translate-x-1'
                }`}
              />
            </button>
            <span className={`text-xs font-medium transition-colors ${showDebug ? 'text-[#004643]' : 'text-gray-500'}`}>
              Debug
            </span>
          </div>
        </div>
      </div>
      
      <div className="flex-1 overflow-y-auto">

      {/* Decision */}
      <div
        className="mb-4 p-3 rounded-lg text-center"
        style={{
          backgroundColor:
            result.approval_decision === 'APPROVED'
              ? '#dcfce7'
              : result.approval_decision === 'MANUAL_REVIEW'
                ? '#fef3c7'
                : '#fee2e2',
        }}
      >
        <div
          className="text-xl font-bold"
          style={{
            color:
              result.approval_decision === 'APPROVED'
                ? '#166534'
                : result.approval_decision === 'MANUAL_REVIEW'
                  ? '#92400e'
                  : '#991b1b',
          }}
        >
          {result.approval_decision}
        </div>
        <div
          className="text-xs mt-1"
          style={{
            color:
              result.approval_decision === 'APPROVED'
                ? '#166534'
                : result.approval_decision === 'MANUAL_REVIEW'
                  ? '#92400e'
                  : '#991b1b',
          }}
        >
          {(result.default_probability * 100).toFixed(1)}% Default Risk
        </div>
      </div>

      {/* Loan Details */}
      {result.approval_decision === 'APPROVED' && (
        <div className="space-y-2 mb-4">
          <div className="grid grid-cols-2 gap-2 text-sm">
            <div>
              <p className="text-xs text-gray-600">Loan Amount</p>
              <p className="text-sm font-bold text-[#004643]">
                {result.recommended_loan_amount_kes.toLocaleString()} KES
              </p>
            </div>
            <div>
              <p className="text-xs text-gray-600">Interest Rate</p>
              <p className="text-sm font-bold text-[#004643]">
                {result.interest_rate_annual}% annual
              </p>
            </div>
            <div>
              <p className="text-xs text-gray-600">Loan Term</p>
              <p className="text-sm font-bold text-[#004643]">
                {result.loan_term_months} months
              </p>
            </div>
            <div>
              <p className="text-xs text-gray-600">Default Risk</p>
              <p className="text-sm font-bold text-[#004643]">
                {(result.default_probability * 100).toFixed(1)}%
              </p>
            </div>
          </div>
        </div>
      )}



      {showDebug ? (
        <div className="h-full overflow-hidden">
          <DebugView result={result} farmerData={farmerData} />
        </div>
      ) : (
        <>
          {/* Risk Profile Chart */}
          <div className="mb-4">
            <p className="text-sm font-semibold text-[#004643] mb-2">Risk Profile</p>
            <div className="h-48">
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart data={radarData}>
                  <PolarGrid />
                  <PolarAngleAxis dataKey="factor" tick={{ fontSize: 9 }} />
                  <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fontSize: 8 }} tickCount={3} />
                  <Radar
                    name="Risk Score"
                    dataKey="score"
                    stroke="#004643"
                    fill="#004643"
                    fillOpacity={0.3}
                    strokeWidth={2}
                  />
                </RadarChart>
              </ResponsiveContainer>
            </div>
            <p className="text-xs text-gray-500 text-center mt-1">Higher values = lower risk</p>
          </div>

          {/* Risk Factors */}
          <div>
            <p className="text-sm text-gray-600 mb-2">Key Decision Factors</p>
            <div className="flex flex-wrap gap-2">
              {result.primary_risk_factors?.map((factor, index) => (
                <span 
                  key={index} 
                  className={`px-2.5 py-1 rounded-full text-xs font-medium text-white ${factor.impact > 0 ? 'bg-red-500' : 'bg-green-500'}`}>
                  {factor.feature.replace(/_/g, ' ')}
                </span>
              ))}
            </div>
          </div>
        </>
      )}
      </div>
    </div>
  );
}