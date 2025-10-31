"""
Generate Realistic Farmer Credit Data
Creates 2000+ realistic farmer profiles with proper correlations and patterns
Based on Kenyan smallholder farmer characteristics
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import random
from pathlib import Path

# Set random seeds for reproducibility
np.random.seed(42)
random.seed(42)

class FarmerDataGenerator:
    """Generate realistic farmer credit data with proper correlations"""
    
    def __init__(self):
        # Define realistic ranges and correlations based on Kenyan agriculture
        self.feature_ranges = {
            'bill_payment_consistency': (0.1, 0.98),
            'farm_efficiency': (1.0, 9.5),
            'mpesa_average_balance': (500, 45000),
            'sacco_score_institutional': (300, 850),
            'ndvi': (-0.1, 0.95),
            'drought_risk': (0.05, 0.9),
            'account_age_months': (3, 120),
            'farm_size': (0.2, 12.0),
            'land_value': (15000, 800000),
            'net_income': (8000, 350000)
        }
        
        # Define farmer archetypes with realistic distributions
        self.archetypes = {
            'excellent': {
                'weight': 0.15,  # 15% of farmers
                'base_default_prob': 0.08,
                'variance': 0.05
            },
            'good': {
                'weight': 0.25,  # 25% of farmers
                'base_default_prob': 0.18,
                'variance': 0.08
            },
            'average': {
                'weight': 0.35,  # 35% of farmers
                'base_default_prob': 0.35,
                'variance': 0.12
            },
            'struggling': {
                'weight': 0.20,  # 20% of farmers
                'base_default_prob': 0.65,
                'variance': 0.15
            },
            'high_risk': {
                'weight': 0.05,  # 5% of farmers
                'base_default_prob': 0.85,
                'variance': 0.08
            }
        }
    
    def generate_correlated_features(self, archetype: str, n_samples: int) -> Dict[str, np.ndarray]:
        """Generate correlated features for a specific farmer archetype"""
        
        # Base multipliers for each archetype
        multipliers = {
            'excellent': {
                'bill_payment_consistency': (0.85, 0.98),
                'farm_efficiency': (7.0, 9.5),
                'mpesa_average_balance': (15000, 45000),
                'sacco_score_institutional': (720, 850),
                'ndvi': (0.7, 0.95),
                'drought_risk': (0.05, 0.25),
                'account_age_months': (24, 120),
                'farm_size': (3.0, 12.0),
                'land_value': (200000, 800000),
                'net_income': (100000, 350000)
            },
            'good': {
                'bill_payment_consistency': (0.7, 0.9),
                'farm_efficiency': (5.5, 7.5),
                'mpesa_average_balance': (8000, 25000),
                'sacco_score_institutional': (650, 750),
                'ndvi': (0.6, 0.8),
                'drought_risk': (0.15, 0.35),
                'account_age_months': (18, 60),
                'farm_size': (2.0, 6.0),
                'land_value': (120000, 300000),
                'net_income': (60000, 150000)
            },
            'average': {
                'bill_payment_consistency': (0.5, 0.75),
                'farm_efficiency': (4.0, 6.5),
                'mpesa_average_balance': (3000, 15000),
                'sacco_score_institutional': (550, 680),
                'ndvi': (0.4, 0.7),
                'drought_risk': (0.25, 0.55),
                'account_age_months': (12, 48),
                'farm_size': (1.0, 4.0),
                'land_value': (60000, 200000),
                'net_income': (25000, 100000)
            },
            'struggling': {
                'bill_payment_consistency': (0.3, 0.6),
                'farm_efficiency': (2.5, 5.0),
                'mpesa_average_balance': (1000, 8000),
                'sacco_score_institutional': (450, 580),
                'ndvi': (0.2, 0.5),
                'drought_risk': (0.45, 0.75),
                'account_age_months': (6, 36),
                'farm_size': (0.5, 2.5),
                'land_value': (25000, 100000),
                'net_income': (12000, 50000)
            },
            'high_risk': {
                'bill_payment_consistency': (0.1, 0.4),
                'farm_efficiency': (1.0, 3.5),
                'mpesa_average_balance': (500, 4000),
                'sacco_score_institutional': (300, 480),
                'ndvi': (-0.1, 0.3),
                'drought_risk': (0.6, 0.9),
                'account_age_months': (3, 24),
                'farm_size': (0.2, 1.5),
                'land_value': (15000, 60000),
                'net_income': (8000, 30000)
            }
        }
        
        ranges = multipliers[archetype]
        features = {}
        
        # Generate base features with some correlation
        for feature, (min_val, max_val) in ranges.items():
            if feature == 'bill_payment_consistency':
                # Base feature - normal distribution within range
                features[feature] = np.random.uniform(min_val, max_val, n_samples)
            
            elif feature == 'farm_efficiency':
                # Correlated with bill payment consistency
                base_correlation = features['bill_payment_consistency'] * 0.6
                noise = np.random.uniform(-0.2, 0.2, n_samples)
                normalized = base_correlation + noise
                features[feature] = min_val + (max_val - min_val) * np.clip(normalized, 0, 1)
            
            elif feature == 'mpesa_average_balance':
                # Correlated with both bill payment and farm efficiency
                base_correlation = (features['bill_payment_consistency'] * 0.4 + 
                                  (features['farm_efficiency'] / 10) * 0.4)
                noise = np.random.uniform(-0.3, 0.3, n_samples)
                normalized = base_correlation + noise
                features[feature] = min_val + (max_val - min_val) * np.clip(normalized, 0, 1)
            
            elif feature == 'sacco_score_institutional':
                # Correlated with payment consistency and balance
                base_correlation = (features['bill_payment_consistency'] * 0.5 + 
                                  np.clip(features['mpesa_average_balance'] / 50000, 0, 1) * 0.3)
                noise = np.random.uniform(-0.2, 0.2, n_samples)
                normalized = base_correlation + noise
                features[feature] = min_val + (max_val - min_val) * np.clip(normalized, 0, 1)
            
            elif feature == 'ndvi':
                # Correlated with farm efficiency (crop health)
                base_correlation = features['farm_efficiency'] / 10
                noise = np.random.uniform(-0.3, 0.3, n_samples)
                normalized = base_correlation + noise
                features[feature] = min_val + (max_val - min_val) * np.clip(normalized, 0, 1)
            
            elif feature == 'drought_risk':
                # Inversely correlated with NDVI and farm efficiency
                base_correlation = 1.0 - (features['ndvi'] * 0.6 + features['farm_efficiency'] / 10 * 0.2)
                noise = np.random.uniform(-0.2, 0.2, n_samples)
                normalized = base_correlation + noise
                features[feature] = min_val + (max_val - min_val) * np.clip(normalized, 0, 1)
            
            elif feature == 'account_age_months':
                # Older accounts tend to have better payment history
                base_correlation = features['bill_payment_consistency'] * 0.7
                noise = np.random.uniform(-0.3, 0.3, n_samples)
                normalized = base_correlation + noise
                features[feature] = min_val + (max_val - min_val) * np.clip(normalized, 0, 1)
            
            elif feature == 'farm_size':
                # Correlated with efficiency and income potential
                base_correlation = features['farm_efficiency'] / 10 * 0.6
                noise = np.random.uniform(-0.4, 0.4, n_samples)
                normalized = base_correlation + noise
                features[feature] = min_val + (max_val - min_val) * np.clip(normalized, 0, 1)
            
            elif feature == 'land_value':
                # Correlated with farm size and NDVI
                base_correlation = (np.clip(features['farm_size'] / 12, 0, 1) * 0.5 + 
                                  np.clip(features['ndvi'], 0, 1) * 0.3)
                noise = np.random.uniform(-0.3, 0.3, n_samples)
                normalized = base_correlation + noise
                features[feature] = min_val + (max_val - min_val) * np.clip(normalized, 0, 1)
            
            elif feature == 'net_income':
                # Correlated with farm size, efficiency, and land value
                base_correlation = (np.clip(features['farm_size'] / 12, 0, 1) * 0.4 + 
                                  features['farm_efficiency'] / 10 * 0.3 +
                                  np.clip(features['land_value'] / 800000, 0, 1) * 0.2)
                noise = np.random.uniform(-0.3, 0.3, n_samples)
                normalized = base_correlation + noise
                features[feature] = min_val + (max_val - min_val) * np.clip(normalized, 0, 1)
        
        return features
    
    def calculate_default_probability(self, features: Dict[str, np.ndarray], archetype: str) -> np.ndarray:
        """Calculate realistic default probability based on features and archetype"""
        
        n_samples = len(features['bill_payment_consistency'])
        base_prob = self.archetypes[archetype]['base_default_prob']
        variance = self.archetypes[archetype]['variance']
        
        # FIXED: More balanced feature weights (no single dominant feature)
        weights = {
            'bill_payment_consistency': -0.25,  # High impact but not overwhelming
            'farm_efficiency': -0.15,           # Reduced from -0.2 to prevent dominance
            'mpesa_average_balance': -0.20,     # Increased importance
            'sacco_score_institutional': -0.15, # Increased importance
            'ndvi': -0.12,                      # Increased importance
            'drought_risk': +0.18,              # Reduced to balance
            'account_age_months': -0.10,        # Increased importance
            'farm_size': -0.08,                 # Increased importance
            'land_value': -0.06,                # Increased importance
            'net_income': -0.12                 # Increased importance
        }
        
        # Normalize features to 0-1 scale for calculation
        normalized_features = {}
        for feature, values in features.items():
            min_val, max_val = self.feature_ranges[feature]
            normalized_features[feature] = (values - min_val) / (max_val - min_val)
        
        # Calculate weighted score
        score_adjustment = np.zeros(n_samples)
        for feature, weight in weights.items():
            score_adjustment += normalized_features[feature] * weight
        
        # Apply adjustment to base probability with smoother transitions
        score_adjustment = np.tanh(score_adjustment)  # Smooth the adjustment to prevent cliffs
        default_probs = base_prob + score_adjustment * variance * 0.8  # Reduce variance impact
        
        # Add more realistic noise
        noise = np.random.normal(0, variance * 0.2, n_samples)  # Reduced noise
        default_probs += noise
        
        # Apply sigmoid-like smoothing to prevent hard boundaries
        default_probs = 1 / (1 + np.exp(-5 * (default_probs - 0.5)))  # Sigmoid around 0.5
        
        # Ensure probabilities are in valid range with more realistic bounds
        default_probs = np.clip(default_probs, 0.05, 0.95)
        
        return default_probs
    
    def assign_risk_categories(self, default_probs: np.ndarray) -> List[str]:
        """Assign risk categories based on default probabilities"""
        categories = []
        for prob in default_probs:
            if prob <= 0.10:
                categories.append('VERY_LOW_RISK')
            elif prob <= 0.25:
                categories.append('LOW_RISK')
            elif prob <= 0.50:
                categories.append('MEDIUM_RISK')
            else:
                categories.append('HIGH_RISK')
        return categories
    
    def generate_dataset(self, total_samples: int = 10000) -> pd.DataFrame:
        """Generate complete realistic dataset"""
        
        print(f"Generating {total_samples} realistic farmer profiles...")
        
        all_data = []
        farmer_id_counter = 1
        
        # Generate samples for each archetype
        for archetype, config in self.archetypes.items():
            n_samples = int(total_samples * config['weight'])
            print(f"   {archetype.title()}: {n_samples} samples")
            
            # Generate correlated features
            features = self.generate_correlated_features(archetype, n_samples)
            
            # Calculate default probabilities
            default_probs = self.calculate_default_probability(features, archetype)
            
            # Assign risk categories
            risk_categories = self.assign_risk_categories(default_probs)
            
            # Create farmer records
            for i in range(n_samples):
                farmer_data = {
                    'farmer_id': f'FARMER_{farmer_id_counter:05d}',
                    'bill_payment_consistency': round(features['bill_payment_consistency'][i], 3),
                    'farm_efficiency': round(features['farm_efficiency'][i], 1),
                    'mpesa_average_balance': round(features['mpesa_average_balance'][i], 2),
                    'sacco_score_institutional': round(features['sacco_score_institutional'][i], 1),
                    'ndvi': round(features['ndvi'][i], 3),
                    'drought_risk': round(features['drought_risk'][i], 3),
                    'account_age_months': int(features['account_age_months'][i]),
                    'farm_size': round(features['farm_size'][i], 1),
                    'land_value': round(features['land_value'][i], 2),
                    'net_income': round(features['net_income'][i], 2),
                    'default_probability': round(default_probs[i], 3),
                    'risk_category': risk_categories[i],
                    'archetype': archetype  # For analysis purposes
                }
                all_data.append(farmer_data)
                farmer_id_counter += 1
        
        # Create DataFrame and shuffle
        df = pd.DataFrame(all_data)
        df = df.sample(frac=1, random_state=42).reset_index(drop=True)
        
        print(f"Generated {len(df)} total farmer profiles")
        print(f"Risk distribution:")
        risk_dist = df['risk_category'].value_counts()
        for risk, count in risk_dist.items():
            print(f"   {risk}: {count} ({count/len(df)*100:.1f}%)")
        
        return df
    
    def split_and_save_data(self, df: pd.DataFrame, output_dir: str = "data") -> None:
        """Split data into train/val/test and save to CSV files"""
        
        print(f"\nSplitting and saving data to {output_dir}/...")
        
        # Stratified split to maintain risk distribution
        from sklearn.model_selection import train_test_split
        
        # First split: train vs (val+test) - 70/30
        train_df, temp_df = train_test_split(
            df, test_size=0.3, random_state=42, 
            stratify=df['risk_category']
        )
        
        # Second split: val vs test - 15/15
        val_df, test_df = train_test_split(
            temp_df, test_size=0.5, random_state=42,
            stratify=temp_df['risk_category']
        )
        
        # Remove archetype column (was just for generation)
        train_df = train_df.drop('archetype', axis=1)
        val_df = val_df.drop('archetype', axis=1)
        test_df = test_df.drop('archetype', axis=1)
        
        # Save to CSV files
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        train_df.to_csv(output_path / "training_data.csv", index=False)
        val_df.to_csv(output_path / "validation_data.csv", index=False)
        test_df.to_csv(output_path / "test_data.csv", index=False)
        
        print(f"Saved datasets:")
        print(f"   Training: {len(train_df)} samples -> training_data.csv")
        print(f"   Validation: {len(val_df)} samples -> validation_data.csv")
        print(f"   Test: {len(test_df)} samples -> test_data.csv")
        
        # Print feature statistics
        print(f"\nFeature Statistics (Training Set):")
        for feature in ['bill_payment_consistency', 'farm_efficiency', 'mpesa_average_balance', 
                       'default_probability']:
            mean_val = train_df[feature].mean()
            std_val = train_df[feature].std()
            print(f"   {feature}: μ={mean_val:.3f}, σ={std_val:.3f}")

def main():
    """Generate realistic farmer credit data"""
    
    print("Realistic Farmer Credit Data Generator")
    print("=" * 50)
    
    # Create generator
    generator = FarmerDataGenerator()
    
    # Generate optimal dataset (10K samples - sweet spot for LightGBM)
    df = generator.generate_dataset(total_samples=10000)
    
    # Split and save
    generator.split_and_save_data(df)
    
    print(f"\nSUCCESS: Realistic dataset generated!")
    print(f"Now retrain the model with: python models/train_model.py")
    print(f"The model should perform much better with 10000 diverse samples")

if __name__ == "__main__":
    import sys
    
    # Allow custom sample size from command line
    if len(sys.argv) > 1:
        try:
            custom_size = int(sys.argv[1])
            print(f"🎯 Using custom size: {custom_size:,} samples")
            
            generator = FarmerDataGenerator()
            df = generator.generate_dataset(total_samples=custom_size)
            generator.split_and_save_data(df)
            
            print(f"\n🎉 SUCCESS: {custom_size:,} sample dataset generated!")
        except ValueError:
            print("❌ Invalid sample size. Using default.")
            main()
    else:
        main()