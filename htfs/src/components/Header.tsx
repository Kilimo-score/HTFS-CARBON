'use client';

import Image from 'next/image';
import { Plus } from 'lucide-react';
import ValidationGuide from './ValidationGuide';

interface HeaderProps {
  onNewTest?: () => void;
  showSlider?: boolean;
  onToggleSlider?: () => void;
}

export default function Header({ onNewTest, showSlider, onToggleSlider }: HeaderProps) {
  return (
    <header className="bg-[#004643] text-white py-2 border-b">
      <div className="max-w-full mx-auto px-6 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Image 
            src="/logo.svg" 
            alt="HFTS Logo" 
            width={40} 
            height={40}
            className="w-10 h-10"
          />
          <div>
            <h1 className="text-xl font-semibold">KILIMO SCORE</h1>
            <p className="text-xs text-gray-300">Farmer Credit Assessment</p>
          </div>
        </div>
        
        <div className="flex items-center gap-6">
          {onToggleSlider && (
            <div className="flex items-center gap-3">
              <span className={`text-sm font-medium transition-colors ${!showSlider ? 'text-white' : 'text-gray-400'}`}>
                Manual
              </span>
              <button
                onClick={onToggleSlider}
                className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-white focus:ring-offset-2 focus:ring-offset-[#004643] ${
                  showSlider ? 'bg-white' : 'bg-gray-600'
                }`}
              >
                <span
                  className={`inline-block h-4 w-4 transform rounded-full transition-transform ${
                    showSlider ? 'translate-x-6 bg-[#004643]' : 'translate-x-1 bg-white'
                  }`}
                />
              </button>
              <span className={`text-sm font-medium transition-colors ${showSlider ? 'text-white' : 'text-gray-400'}`}>
                Slider
              </span>
            </div>
          )}
          
          <ValidationGuide />
          
          {onNewTest && (
            <button
              onClick={onNewTest}
              className="p-2 text-white hover:text-gray-300 transition-colors"
              title="New Test"
            >
              <Plus size={20} />
            </button>
          )}
          
          <div className="text-sm text-gray-300">
            {new Date().toLocaleDateString()}
          </div>
        </div>
      </div>
    </header>
  );
}