# HFTS Training Data

This directory contains CSV files for training the HFTS (Hybrid Financial Technology System) machine learning model.

## Data Files

### training_data.csv
- **Purpose**: Main training dataset for model development
- **Records**: 30 farmer profiles with known outcomes
- **Usage**: Model training and parameter optimization

### validation_data.csv
- **Purpose**: Validation dataset for hyperparameter tuning
- **Records**: 10 farmer profiles for model validation
- **Usage**: Model selection and preventing overfitting

### test_data.csv
- **Purpose**: Final test dataset for model evaluation
- **Records**: 5 farmer profiles for final performance assessment
- **Usage**: Unbiased model performance evaluation

## Data Schema

All CSV files contain the following columns:

### Identifiers
- `farmer_id`: Unique farmer identifier (string)

### Features (Input Variables)
1. **bill_payment_consistency** (float, 0.0-1.0): Percentage of months with utility bill payments via M-Pesa
2. **farm_efficiency** (float, 0.0-10.0): Farm productivity efficiency score (yield per acre normalized)
3. **mpesa_average_balance** (float, 0.0-500000.0): Average M-Pesa wallet balance over 6 months (KES)
4. **sacco_score_institutional** (float, 300.0-850.0): SACCO institutional credit score
5. **ndvi** (float, -1.0-1.0): Normalized Difference Vegetation Index (satellite crop health)
6. **drought_risk** (float, 0.0-1.0): Drought risk probability for farm location
7. **account_age_months** (int, 1-120): Months since first M-Pesa account creation
8. **farm_size** (float, 0.1-50.0): Farm size in acres (satellite verified)
9. **land_value** (float, 10000.0-5000000.0): Estimated land value in KES (per acre basis)
10. **net_income** (float, 0.0-1000000.0): Annual net farm income in KES

### Target Variables
- `default_probability` (float, 0.0-1.0): Probability of loan default
- `risk_category` (string): Risk classification (VERY_LOW_RISK, LOW_RISK, MEDIUM_RISK, HIGH_RISK)

## Feature Weights

Features are weighted according to their importance:

### Tier 1 (Weight: 1.00) - High Impact
- bill_payment_consistency
- farm_efficiency
- mpesa_average_balance

### Tier 2 (Weight: 0.67) - Medium Impact
- sacco_score_institutional
- ndvi
- drought_risk
- account_age_months

### Tier 3 (Weight: 0.33) - Low Impact
- farm_size
- land_value
- net_income

## Data Quality Notes

- All data is synthetic but based on realistic Kenyan agricultural and financial patterns
- Missing values are not present in the current dataset
- All features are within their defined constraint ranges
- Risk categories are balanced across the training set for robust model training

## Usage in Code

```python
from app.config import get_training_data_paths
import pandas as pd

# Load training data
data_paths = get_training_data_paths()
training_df = pd.read_csv(data_paths["training"])
validation_df = pd.read_csv(data_paths["validation"])
test_df = pd.read_csv(data_paths["test"])
```