'use client';

import { getExpectedResult } from '../constants/sliderCalibration';

interface RiskPillsProps {
  onLoadSample: (type: 'low' | 'medium' | 'high' | 'very-low' | 'very-high') => void;
}

export default function RiskPills({ onLoadSample }: RiskPillsProps) {
  const riskLevels = [
    { 
      type: 'very-low' as const, 
      label: 'Very Low', 
      sliderValue: 10,
      color: 'from-emerald-500 to-emerald-600 hover:from-emerald-600 hover:to-emerald-700',
      description: 'Excellent farmer profile'
    },
    { 
      type: 'low' as const, 
      label: 'Low', 
      sliderValue: 25,
      color: 'from-green-500 to-green-600 hover:from-green-600 hover:to-green-700',
      description: 'Good farmer profile'
    },
    { 
      type: 'medium' as const, 
      label: 'Medium', 
      sliderValue: 50,
      color: 'from-yellow-500 to-yellow-600 hover:from-yellow-600 hover:to-yellow-700',
      description: 'Average farmer profile'
    },
    { 
      type: 'high' as const, 
      label: 'High', 
      sliderValue: 75,
      color: 'from-orange-500 to-orange-600 hover:from-orange-600 hover:to-orange-700',
      description: 'Struggling farmer profile'
    },
    { 
      type: 'very-high' as const, 
      label: 'Very High', 
      sliderValue: 90,
      color: 'from-red-500 to-red-600 hover:from-red-600 hover:to-red-700',
      description: 'High-risk farmer profile'
    }
  ];

  return (
    <div className="w-full max-w-md mx-auto py-2">
      <div className="text-center">
        <h3 className="text-sm font-semibold text-gray-700 mb-3 tracking-wide">
          Select Risk Level
        </h3>

        <div className="flex flex-wrap justify-center gap-2">
          {riskLevels.map((level) => {
            const expected = getExpectedResult(level.sliderValue);
            
            return (
              <button
                key={level.type}
                onClick={() => onLoadSample(level.type)}
                className={`px-3.5 py-1.5 rounded-full text-xs font-semibold 
                  text-white bg-gradient-to-br ${level.color}
                  shadow-[0_2px_5px_rgba(0,0,0,0.1)]
                  hover:shadow-[0_4px_10px_rgba(0,0,0,0.15)]
                  transition-all duration-200 transform hover:scale-[1.05]
                  focus:outline-none focus:ring-2 focus:ring-offset-1 focus:ring-gray-300`}
                title={`${level.description} – Expected: ${expected.expected_default_pct.toFixed(1)}% default, ${expected.expected_decision}`}
              >
                {level.label}
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
