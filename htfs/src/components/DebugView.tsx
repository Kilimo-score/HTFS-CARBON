'use client';

import { ScoreResult, FarmerData } from '../types/farmer';

interface DebugViewProps {
    result: ScoreResult;
    farmerData: FarmerData;
}

interface StackedDataItem {
    name: string;
    value: number;
    start: number;
    end: number;
    type: 'positive' | 'negative';
    color: string;
}

export default function DebugView({ result, farmerData }: DebugViewProps) {
    // Format feature values for display
    const formatValue = (key: string, value: number): string => {
        switch (key) {
            case 'bill_payment_consistency':
            case 'ndvi':
            case 'drought_risk':
                return value.toFixed(3);
            case 'farm_efficiency':
            case 'farm_size':
                return value.toFixed(1);
            case 'mpesa_average_balance':
            case 'land_value':
            case 'net_income':
                return value.toLocaleString();
            case 'sacco_score_institutional':
            case 'account_age_months':
                return Math.round(value).toString();
            default:
                return value.toString();
        }
    };

    // Get SHAP values if available, otherwise create mock data for visualization
    const shapValues = result.explainability?.feature_impacts || [];
    const baseScore = result.explainability?.base_score || 0.5;

    // Sort SHAP values by absolute impact
    const sortedShapValues = [...shapValues].sort((a, b) => Math.abs(b.impact) - Math.abs(a.impact));

    // Create waterfall chart data - use SHAP if available, otherwise create feature importance visualization
    const waterfallData = sortedShapValues.length > 0
        ? sortedShapValues.map((impact) => ({
            name: impact.feature.replace(/_/g, ' '),
            value: impact.impact,
            // CORRECT: Positive impact = higher default probability = RED (risky)
            // Negative impact = lower default probability = GREEN (safe)
            fill: impact.impact >= 0 ? '#ef4444' : '#10b981'
        }))
        : [];

    return (
        <div className="space-y-3 text-xs font-mono h-full max-h-[70vh] overflow-y-auto pr-2 bg-white text-black">
            {/* Model Output */}
            <div className="bg-gray-100 text-black p-3 rounded border">
                <div className="text-gray-800 font-bold mb-2">MODEL OUTPUT</div>
                <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-gray-700">
                    <div>default_prob: {result.default_probability.toFixed(6)}</div>
                    <div>repayment_score: {result.repayment_score.toFixed(6)}</div>
                    <div>confidence: {result.repayment_confidence.toFixed(4)}</div>
                    <div>risk_category: {result.risk_category}</div>
                    <div>decision: {result.approval_decision}</div>
                    <div>loan_kes: {result.recommended_loan_amount_kes.toLocaleString()}</div>
                </div>
            </div>

            {/* Feature Impact Waterfall Chart */}
            {waterfallData.length > 0 && (
                <div className="bg-white p-3 rounded border border-gray-300">
                    <div className="text-gray-800 font-bold mb-2">FEATURE IMPACT WATERFALL</div>
                    <div className="text-gray-600 mb-2">{shapValues.length > 0 ? `SHAP base_score: ${baseScore.toFixed(4)}` : 'Estimated feature contributions'}</div>
                    {/* Stacked Area Chart - Cumulative Risk Buildup */}
                    <div className="mb-3 !bg-white !border !border-gray-300 rounded p-3">
                        <div className="!text-gray-800 !text-xs font-bold mb-3">Cumulative Risk Buildup</div>

                        <div className="relative h-32 !bg-gray-50 border rounded overflow-hidden">
                            {(() => {
                                // Calculate cumulative values for stacked areas
                                let cumulativePositive = baseScore;
                                let cumulativeNegative = baseScore;
                                const stackedData: StackedDataItem[] = [];

                                // Sort by impact magnitude for better stacking
                                const sortedData = [...waterfallData].sort((a, b) => Math.abs(b.value) - Math.abs(a.value));

                                sortedData.forEach((point, idx) => {
                                    if (point.value >= 0) {
                                        stackedData.push({
                                            name: point.name,
                                            value: point.value,
                                            start: cumulativePositive,
                                            end: cumulativePositive + point.value,
                                            type: 'positive',
                                            color: `hsl(${0 + idx * 15}, 60%, ${50 + idx * 5}%)` // Red variations
                                        });
                                        cumulativePositive += point.value;
                                    } else {
                                        stackedData.push({
                                            name: point.name,
                                            value: point.value,
                                            start: cumulativeNegative + point.value,
                                            end: cumulativeNegative,
                                            type: 'negative',
                                            color: `hsl(${120 + idx * 20}, 60%, ${50 + idx * 5}%)` // Green variations
                                        });
                                        cumulativeNegative += point.value;
                                    }
                                });

                                const maxValue = Math.max(cumulativePositive, baseScore);
                                const minValue = Math.min(cumulativeNegative, baseScore);
                                const range = maxValue - minValue;

                                return (
                                    <>
                                        {/* Baseline */}
                                        <div
                                            className="absolute w-full h-px !bg-gray-600 z-10"
                                            style={{
                                                bottom: `${((baseScore - minValue) / range) * 100}%`
                                            }}
                                        />

                                        {/* Stacked areas */}
                                        {stackedData.map((area, idx) => {
                                            const bottomPercent = ((area.start - minValue) / range) * 100;
                                            const heightPercent = ((area.end - area.start) / range) * 100;
                                            const widthPercent = 80; // Fixed width for all areas
                                            const leftPercent = 10; // Centered

                                            return (
                                                <div key={idx}>
                                                    {/* Area segment */}
                                                    <div
                                                        className="absolute opacity-80 border-r border-white"
                                                        style={{
                                                            left: `${leftPercent}%`,
                                                            width: `${widthPercent}%`,
                                                            bottom: `${bottomPercent}%`,
                                                            height: `${Math.abs(heightPercent)}%`,
                                                            backgroundColor: area.color
                                                        }}
                                                        title={`${area.name}: ${area.value >= 0 ? '+' : ''}${area.value.toFixed(4)}`}
                                                    />
                                                </div>
                                            );
                                        })}

                                        {/* Y-axis labels */}
                                        <div className="absolute left-1 top-2 !text-xs !text-gray-600">
                                            {maxValue.toFixed(2)}
                                        </div>
                                        <div className="absolute left-1 bottom-2 !text-xs !text-gray-600">
                                            {minValue.toFixed(2)}
                                        </div>

                                        {/* Final score indicator */}
                                        <div
                                            className="absolute right-2 w-2 h-2 !bg-blue-600 rounded-full !border-2 !border-white z-20"
                                            style={{
                                                bottom: `${((result.default_probability - minValue) / range) * 100}%`
                                            }}
                                            title={`Final Score: ${result.default_probability.toFixed(4)}`}
                                        />
                                    </>
                                );
                            })()}
                        </div>

                        {/* Legend */}
                        <div className="flex gap-4 mt-2 !text-xs">
                            <div className="flex items-center gap-1">
                                <div className="w-3 h-2 !bg-red-500 opacity-80"></div>
                                <span className="!text-gray-600">Increases Risk (Positive Impact)</span>
                            </div>
                            <div className="flex items-center gap-1">
                                <div className="w-3 h-2 !bg-green-500 opacity-80"></div>
                                <span className="!text-gray-600">Reduces Risk (Negative Impact)</span>
                            </div>
                            <div className="flex items-center gap-1">
                                <div className="w-2 h-2 !bg-blue-600 rounded-full"></div>
                                <span className="!text-gray-600">Final Score</span>
                            </div>
                        </div>
                    </div>

                    {/* Simple bar visualization */}
                    <div className="space-y-2 mb-3">
                        {waterfallData.map((impact, idx) => {
                            // Calculate bar width - normalize to make small values visible
                            const maxAbsValue = Math.max(...waterfallData.map(d => Math.abs(d.value)));
                            const normalizedWidth = maxAbsValue > 0 ? (Math.abs(impact.value) / maxAbsValue) * 80 + 10 : 10; // 10-90% width

                            return (
                                <div key={idx} className="flex items-center gap-3">
                                    <span className="text-gray-700 text-xs w-28 flex-shrink-0 text-right">{impact.name}:</span>
                                    <div className="flex items-center gap-2 flex-1">
                                        <div className="w-32 h-3 bg-gray-200 rounded relative flex-shrink-0">
                                            {/* Center line */}
                                            <div className="absolute left-1/2 w-px h-full bg-gray-400"></div>
                                            {/* Impact bar */}
                                            <div
                                                className={`h-2 rounded ${impact.value >= 0 ? 'bg-red-500' : 'bg-green-500'} absolute top-0.5`}
                                                style={{
                                                    width: `${Math.min(normalizedWidth, 45)}%`, // Max 45% so it doesn't go past center
                                                    left: impact.value >= 0 ? '50%' : `${50 - Math.min(normalizedWidth, 45)}%`
                                                }}
                                            />
                                        </div>
                                        <span className={`text-xs font-bold flex-shrink-0 ${impact.value >= 0 ? 'text-red-600' : 'text-green-600'}`}>
                                            {impact.value >= 0 ? '+' : ''}{impact.value.toFixed(4)}
                                        </span>
                                    </div>
                                </div>
                            );
                        })}
                    </div>

                    <div className="space-y-1">
                        {waterfallData.map((impact, idx) => (
                            <div key={idx} className="flex justify-between items-center">
                                <span className="text-gray-700">{impact.name}:</span>
                                <div className="flex items-center gap-2">
                                    <span className={`font-bold ${impact.value >= 0 ? 'text-red-600' : 'text-green-600'}`}>
                                        {impact.value >= 0 ? '+' : ''}{impact.value.toFixed(4)}
                                    </span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Raw Input Features */}
            <div className="bg-white p-3 rounded border border-gray-300">
                <div className="text-gray-800 font-bold mb-2">INPUT FEATURES</div>
                <div className="grid grid-cols-2 gap-x-4 gap-y-1">
                    {Object.entries(farmerData).map(([key, value]) => {
                        if (key === 'farmer_id') return null;
                        return (
                            <div key={key} className="flex justify-between">
                                <span className="text-gray-600 truncate">{key}:</span>
                                <span className="text-gray-800">{formatValue(key, value)}</span>
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* Risk Factors */}
            <div className="bg-white p-3 rounded border border-gray-300">
                <div className="text-gray-800 font-bold mb-2">PRIMARY RISK FACTORS</div>
                <div className="flex flex-wrap gap-1">
                    {result.primary_risk_factors.map((factor, idx) => (
                        <span key={idx} className={`px-2.5 py-1 rounded-full text-xs font-medium text-white ${factor.impact > 0 ? 'bg-red-500' : 'bg-green-500'}`}>
                            {factor.feature.replace(/_/g, ' ')}
                        </span>
                    ))}
                </div>
            </div>

            {/* Model Metadata */}
            <div className="bg-white p-3 rounded border border-gray-300">
                <div className="text-gray-800 font-bold mb-2">MODEL METADATA</div>
                <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-gray-600">
                    <div>algorithm: LightGBM</div>
                    <div>objective: regression</div>
                    <div>features: 10</div>
                    <div>explainer: SHAP</div>
                    <div>thresholds: 0.1/0.25/0.5</div>
                    <div>version: 5.0.0</div>
                </div>
            </div>
        </div>
    );
}