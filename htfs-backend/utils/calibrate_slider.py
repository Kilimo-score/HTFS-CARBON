"""
Risk Slider Calibration Tool

PURPOSE:
Maps user-facing "risk slider" positions (0-100%) to actual model predictions.
This solves the problem where a slider at "50% risk" might not produce
a 50% default probability from the model.

WHAT THIS DOES:
1. Generates synthetic farmer profiles across the entire risk spectrum (0-100%)
2. Sends each profile to the running API server for scoring
3. Records the actual model predictions for each slider position
4. Creates a calibration mapping: slider_position -> expected_model_output
5. Saves calibration data in multiple formats (JSON, TypeScript, summary text)

WHY THIS IS NEEDED:
- The model learns complex patterns from data, so its output range may not be 0-100%
- A "50% risk" farmer by features might predict 28% default probability by the model
- This calibration lets the frontend show: "At this slider position, expect X% default"
- Improves user experience by setting accurate expectations

CALIBRATION PROCESS:
- Generate N farmer profiles (default 20, range 10-50)
- Each profile has features interpolated from low-risk to high-risk
- Low risk (slider 0%): excellent farmer with perfect indicators
- High risk (slider 100%): struggling farmer with all warning signs
- Model scores each profile to get actual predictions

OUTPUTS:
1. data/slider_calibration.json - Full calibration data for backend
2. ../htfs/src/constants/sliderCalibration.ts - TypeScript constants for frontend
3. data/calibration_summary.txt - Human-readable summary

USAGE:
1. Start the API server: python main.py
2. Run this script: python utils/calibrate_slider.py
3. Enter number of calibration points (or use default 20)
4. Frontend can now show accurate predictions for slider positions
"""

import requests
import json
import numpy as np
from pathlib import Path
from datetime import datetime


def generate_farmer_from_risk(risk_level: int):
    """
    Generate synthetic farmer data for a specific risk level.
    
    Creates a farmer profile where all features are interpolated based on
    the risk level. Risk 0% = excellent farmer, Risk 100% = high-risk farmer.
    
    Args:
        risk_level: Integer from 0 to 100 representing risk position
        
    Returns:
        dict: Farmer data matching API input format
    """
    risk = risk_level / 100.0  # Normalize to 0-1 scale
    
    def interpolate(low: float, high: float) -> float:
        """Linear interpolation from low-risk value to high-risk value"""
        return low + (high - low) * risk
    
    # Generate farmer profile with interpolated features
    return {
        'farmer_id': f'CALIBRATION_{risk_level:03d}',
        'bill_payment_consistency': round(interpolate(0.95, 0.25), 3),
        'farm_efficiency': round(interpolate(8.5, 2.0), 1),
        'mpesa_average_balance': round(interpolate(35000, 1500)),
        'sacco_score_institutional': round(interpolate(800, 350)),
        'ndvi': round(interpolate(0.85, 0.15), 3),
        'drought_risk': round(interpolate(0.10, 0.85), 3),
        'account_age_months': round(interpolate(60, 6)),
        'farm_size': round(interpolate(8.0, 0.8), 1),
        'land_value': round(interpolate(400000, 30000)),
        'net_income': round(interpolate(200000, 15000))
    }


def test_model_calibration(num_points=20):
    """
    Test model with different risk levels and create calibration mapping.
    
    Sends farmer profiles across the risk spectrum to the API server
    and records actual model predictions for each slider position.
    
    Args:
        num_points: Number of calibration points to generate (10-50)
        
    Returns:
        list: Calibration data points with slider position and model output
    """
    print(f"Calibrating Risk Slider with {num_points} data points")
    print("=" * 60)
    
    # ========================================
    # Test server connectivity
    # ========================================
    try:
        response = requests.get('http://localhost:8000/health', timeout=5)
        if response.status_code != 200:
            print("Error: Server not responding properly")
            return None
    except:
        print("Error: Cannot connect to server")
        print("Solution: Start server with 'python main.py'")
        return None
    
    calibration_data = []
    
    # Generate evenly spaced test points across full range
    risk_levels = np.linspace(0, 100, num_points, dtype=int)
    
    print("\nSlider Risk → Model Default Prob → Decision")
    print("-" * 60)
    
    # ========================================
    # Test each slider position
    # ========================================
    for risk_level in risk_levels:
        farmer_data = generate_farmer_from_risk(risk_level)
        
        try:
            # Send to API for scoring
            response = requests.post(
                'http://localhost:8000/api/v1/score',
                json=farmer_data,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Record calibration point
                calibration_point = {
                    'slider_risk': int(risk_level),
                    'model_default_prob': result['default_probability'],
                    'model_default_pct': result['default_probability'] * 100,
                    'approval_decision': result['approval_decision'],
                    'risk_category': result['risk_category'],
                    'loan_amount': result['recommended_loan_amount_kes'],
                    'interest_rate': result['interest_rate_annual']
                }
                
                calibration_data.append(calibration_point)
                
                # Display result
                print(f"{risk_level:3d}%       →  {result['default_probability']*100:6.2f}%        → {result['approval_decision']}")
                
            else:
                print(f"{risk_level:3d}%       →  ERROR: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"{risk_level:3d}%       →  ERROR: {e}")
    
    return calibration_data


def analyze_calibration(calibration_data):
    """
    Analyze calibration results and create mapping.
    
    Examines the relationship between slider positions and model outputs,
    identifies decision boundaries, and creates a lookup table.
    
    Args:
        calibration_data: List of calibration points from test_model_calibration()
        
    Returns:
        dict: Mapping from slider position to expected model output
    """
    if not calibration_data:
        print("Error: No calibration data to analyze")
        return None
    
    print(f"\n" + "=" * 60)
    print("Calibration Analysis")
    print("=" * 60)
    
    # ========================================
    # Analyze model's actual output range
    # ========================================
    model_probs = [point['model_default_prob'] for point in calibration_data]
    min_prob = min(model_probs)
    max_prob = max(model_probs)
    
    print(f"\nModel Default Probability Range:")
    print(f"  Min: {min_prob:.4f} ({min_prob*100:.2f}%)")
    print(f"  Max: {max_prob:.4f} ({max_prob*100:.2f}%)")
    print(f"  Range: {(max_prob-min_prob)*100:.2f} percentage points")
    
    # ========================================
    # Identify decision boundaries
    # ========================================
    decisions = {}
    for point in calibration_data:
        decision = point['approval_decision']
        if decision not in decisions:
            decisions[decision] = []
        decisions[decision].append(point['slider_risk'])
    
    print(f"\nDecision Boundaries:")
    for decision, risks in sorted(decisions.items()):
        print(f"  {decision}: slider {min(risks)}-{max(risks)}%")
    
    # ========================================
    # Create calibration lookup table
    # ========================================
    calibration_map = {}
    for point in calibration_data:
        slider_pos = point['slider_risk']
        model_prob = point['model_default_prob']
        
        # Map slider position to expected model behavior
        calibration_map[slider_pos] = {
            'expected_default_prob': model_prob,
            'expected_default_pct': model_prob * 100,
            'expected_decision': point['approval_decision'],
            'expected_risk_category': point['risk_category']
        }
    
    return calibration_map


def save_calibration_data(calibration_data, calibration_map):
    """
    Save calibration results in multiple formats for different consumers.
    
    Creates three output files:
    1. JSON for backend/analysis
    2. TypeScript constants for frontend
    3. Text summary for human review
    
    Args:
        calibration_data: List of all calibration points
        calibration_map: Lookup table from slider position to expected output
    """
    # ========================================
    # Save JSON data for backend
    # ========================================
    calibration_file = Path('data/slider_calibration.json')
    calibration_file.parent.mkdir(exist_ok=True)
    
    with open(calibration_file, 'w') as f:
        json.dump({
            'calibration_data': calibration_data,
            'calibration_map': calibration_map,
            'generated_at': datetime.now().isoformat(),
            'model_version': '5.0.0_regression'
        }, f, indent=2)
    
    print(f"\nCalibration data saved to: {calibration_file}")
    
    # ========================================
    # Create TypeScript constants for frontend
    # ========================================
    ts_file = Path('../htfs/src/constants/sliderCalibration.ts')
    ts_file.parent.mkdir(exist_ok=True, parents=True)
    
    ts_content = f"""// Auto-generated slider calibration data
// Generated from model predictions - DO NOT EDIT MANUALLY
// Generated: {datetime.now().isoformat()}

export const SLIDER_CALIBRATION = {json.dumps(calibration_map, indent=2)};

export const getExpectedResult = (sliderRisk: number) => {{
  // Find closest calibration point
  const calibrationPoints = Object.keys(SLIDER_CALIBRATION).map(Number).sort((a, b) => a - b);
  
  let closestPoint = calibrationPoints[0];
  let minDiff = Math.abs(sliderRisk - closestPoint);
  
  for (const point of calibrationPoints) {{
    const diff = Math.abs(sliderRisk - point);
    if (diff < minDiff) {{
      minDiff = diff;
      closestPoint = point;
    }}
  }}
  
  return SLIDER_CALIBRATION[closestPoint];
}};
"""
    
    with open(ts_file, 'w') as f:
        f.write(ts_content)
    
    print(f"TypeScript constants saved to: {ts_file}")
    
    # ========================================
    # Create human-readable summary
    # ========================================
    summary_file = Path('data/calibration_summary.txt')
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write("Risk Slider Calibration Summary\n")
        f.write("=" * 60 + "\n\n")
        f.write("Slider Position -> Model Prediction -> Decision\n")
        f.write("-" * 60 + "\n")
        for point in calibration_data:
            f.write(f"Slider {point['slider_risk']:3d}% -> "
                   f"Model {point['model_default_pct']:5.1f}% -> "
                   f"{point['approval_decision']}\n")
    
    print(f"Human-readable summary saved to: {summary_file}")


def main():
    """
    Main execution function for slider calibration.
    
    Prompts user for number of calibration points, runs calibration,
    analyzes results, and saves output files.
    """
    print("=" * 70)
    print("Risk Slider Calibration Tool")
    print("=" * 70)
    
    # ========================================
    # Get calibration parameters from user
    # ========================================
    try:
        num_points = int(input("Enter number of calibration points (10-50, default 20): ") or "20")
        num_points = max(10, min(50, num_points))  # Clamp to valid range
    except ValueError:
        num_points = 20
    
    print(f"\nUsing {num_points} calibration points...")
    
    # ========================================
    # Run calibration process
    # ========================================
    calibration_data = test_model_calibration(num_points)
    
    if calibration_data:
        # Analyze results
        calibration_map = analyze_calibration(calibration_data)
        
        if calibration_map:
            # Save for frontend and backend use
            save_calibration_data(calibration_data, calibration_map)
            
            print(f"\n" + "=" * 70)
            print("Calibration Complete!")
            print("=" * 70)
            print("The slider now knows what the model will actually predict")
            print("Frontend can show: 'Slider 50% → Model expects 28.1% default'")
            print("This improves user experience by setting accurate expectations")
            
            return True
    
    print(f"\nCalibration failed")
    return False


if __name__ == "__main__":
    main()