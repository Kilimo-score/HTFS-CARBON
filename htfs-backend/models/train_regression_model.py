"""
LightGBM Regression Model for Default Probability Prediction

MODEL OVERVIEW:
- Algorithm: Gradient Boosted Decision Trees (GBDT) via LightGBM
- Task: Regression (continuous output 0.0-1.0, NOT binary classification)
- Target: Default probability for farmers seeking credit
- Output: Smooth probability scores that change gradually with input features

KEY FEATURES (10 total):
1. bill_payment_consistency - Payment history reliability (0-1)
2. farm_efficiency - Agricultural productivity score (0-10)
3. mpesa_average_balance - Mobile money average balance (KES)
4. sacco_score_institutional - Cooperative credit score (300-850)
5. ndvi - Normalized Difference Vegetation Index (crop health, 0-1)
6. drought_risk - Environmental risk factor (0-1)
7. account_age_months - Length of financial history
8. farm_size - Land area in acres
9. land_value - Estimated property value (KES)
10. net_income - Annual net income (KES)

MODEL PARAMETERS:
- Objective: Regression (MSE/RMSE optimization)
- Learning rate: 0.05 (stable convergence)
- Max depth: 6 (prevents overfitting)
- Num leaves: 31 (balanced tree complexity)
- L1/L2 regularization: 0.1 each (reduces overfitting)
- Early stopping: 20 rounds without improvement
- Subsample: 0.8 (row sampling for robustness)
- Colsample: 0.9 (feature sampling per tree)

EVALUATION METRICS:
- RMSE: Root Mean Squared Error (primary metric)
- MAE: Mean Absolute Error (interpretable average error)
- R²: Coefficient of determination (variance explained)
- MAPE: Mean Absolute Percentage Error
- Cross-validation: 5-fold CV for robust performance estimate
"""

import pandas as pd
import numpy as np
import lightgbm as lgb
from sklearn.model_selection import train_test_split, KFold
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, mean_absolute_percentage_error
import pickle
from pathlib import Path
import sys
import os

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))


def load_all_data():
    """
    Load and combine all available training data from CSV files.
    
    Priority order:
    1. Enhanced data files (training, validation, test)
    2. Fallback to regular data files if enhanced not available
    
    Returns:
        pd.DataFrame: Combined dataset with duplicates removed
    """
    # Primary enhanced data files
    data_files = [
        'data/training_data_enhanced.csv',
        'data/validation_data_enhanced.csv', 
        'data/test_data_enhanced.csv'
    ]
    
    # Fallback files if enhanced don't exist
    fallback_files = [
        'data/training_data.csv',
        'data/validation_data.csv',
        'data/test_data.csv',
        'data/test_data_enhanced.csv'
    ]
    
    dfs = []
    
    # Try enhanced files first
    for file_path in data_files:
        if Path(file_path).exists():
            try:
                df = pd.read_csv(file_path)
                dfs.append(df)
                print(f"Loaded {len(df)} samples from {file_path}")
            except Exception as e:
                print(f"Could not load {file_path}: {e}")
    
    # If no enhanced files, try fallback files
    if not dfs:
        print("Enhanced files not found, trying fallback files...")
        for file_path in fallback_files:
            if Path(file_path).exists():
                try:
                    df = pd.read_csv(file_path)
                    dfs.append(df)
                    print(f"Loaded {len(df)} samples from {file_path}")
                except Exception as e:
                    print(f"Could not load {file_path}: {e}")
    
    if not dfs:
        raise FileNotFoundError("No training data files found! Run: python utils/generate_realistic_data.py")
    
    # Combine all data and remove duplicates based on farmer_id
    combined_df = pd.concat(dfs, ignore_index=True)
    combined_df = combined_df.drop_duplicates(subset=['farmer_id'], keep='first')
    
    print(f"Total combined data: {len(combined_df)} unique samples")
    return combined_df


def train_regression_model():
    """
    Train LightGBM regression model for default probability prediction.
    
    Returns:
        tuple: (trained_model, success_flag)
    """
    print("=" * 60)
    print("Training LightGBM Regression Model")
    print("=" * 60)
    
    # Load all available data
    df = load_all_data()
    
    # Define feature columns
    feature_cols = [
        "bill_payment_consistency", "farm_efficiency", "mpesa_average_balance",
        "sacco_score_institutional", "ndvi", "drought_risk", "account_age_months",
        "farm_size", "land_value", "net_income"
    ]
    
    # Prepare features and continuous target
    X = df[feature_cols]
    y = df['default_probability']  # Continuous target [0, 1]
    
    print(f"\nTarget distribution:")
    print(f"  Min: {y.min():.3f}")
    print(f"  Max: {y.max():.3f}")
    print(f"  Mean: {y.mean():.3f}")
    print(f"  Std: {y.std():.3f}")
    
    # Split data: 70% train, 15% validation, 15% test
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.3, random_state=42
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.5, random_state=42
    )
    
    print(f"\nData splits: Train={len(X_train)}, Val={len(X_val)}, Test={len(X_test)}")
    
    # ========================================
    # Cross-validation for robust evaluation
    # ========================================
    print(f"\nRunning 5-Fold Cross-Validation...")
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = []
    
    for fold, (train_idx, val_idx) in enumerate(kf.split(X)):
        X_train_fold, X_val_fold = X.iloc[train_idx], X.iloc[val_idx]
        y_train_fold, y_val_fold = y.iloc[train_idx], y.iloc[val_idx]
        
        # Quick training for CV with reduced rounds
        train_data_cv = lgb.Dataset(X_train_fold, label=y_train_fold)
        val_data_cv = lgb.Dataset(X_val_fold, label=y_val_fold, reference=train_data_cv)
        
        cv_params = {
            'objective': 'regression',
            'metric': 'rmse',
            'boosting_type': 'gbdt',
            'num_leaves': 31,
            'learning_rate': 0.1,
            'verbose': -1,
            'random_state': 42
        }
        
        cv_model = lgb.train(
            cv_params,
            train_data_cv,
            valid_sets=[val_data_cv],
            num_boost_round=50,
            callbacks=[lgb.early_stopping(stopping_rounds=10), lgb.log_evaluation(0)]
        )
        
        # Clip predictions to valid probability range
        cv_pred = np.clip(cv_model.predict(X_val_fold), 0.0, 1.0)
        cv_rmse = np.sqrt(mean_squared_error(y_val_fold, cv_pred))
        cv_scores.append(cv_rmse)
    
    print(f"  Mean CV RMSE: {np.mean(cv_scores):.4f} ± {np.std(cv_scores):.4f}")
    print(f"  CV Scores: {[f'{score:.4f}' for score in cv_scores]}")
    
    # ========================================
    # Configure regression model parameters
    # ========================================
    params = {
        'objective': 'regression',        # Regression task (not classification)
        'metric': 'rmse',                 # Root mean squared error
        'boosting_type': 'gbdt',          # Gradient boosting decision tree
        'num_leaves': 31,                 # Maximum leaves per tree
        'learning_rate': 0.05,            # Step size for gradient descent
        'max_depth': 6,                   # Maximum tree depth
        'min_data_in_leaf': 20,           # Minimum samples per leaf
        'min_child_samples': 20,          # Same as min_data_in_leaf
        'subsample': 0.8,                 # Row sampling ratio
        'colsample_bytree': 0.9,          # Column sampling ratio
        'subsample_freq': 5,              # Frequency of subsampling
        'lambda_l1': 0.1,                 # L1 regularization
        'lambda_l2': 0.1,                 # L2 regularization
        'min_gain_to_split': 0.1,         # Minimum gain for split
        'verbose': -1,
        'random_state': 42,
        'force_row_wise': True,           # Performance optimization
    }
    
    # Create LightGBM datasets
    train_data = lgb.Dataset(X_train, label=y_train)
    val_data = lgb.Dataset(X_val, label=y_val, reference=train_data)
    
    print("\nTraining regression model...")
    
    # ========================================
    # Train model with early stopping
    # ========================================
    model = lgb.train(
        params,
        train_data,
        valid_sets=[train_data, val_data],
        valid_names=['train', 'val'],
        num_boost_round=200,
        callbacks=[
            lgb.early_stopping(stopping_rounds=20),
            lgb.log_evaluation(period=20)
        ]
    )
    
    # ========================================
    # Generate predictions
    # ========================================
    train_pred = model.predict(X_train)
    val_pred = model.predict(X_val)
    test_pred = model.predict(X_test)
    
    # Check for out-of-range predictions before clipping
    def check_out_of_range(predictions, name):
        out_of_range = ((predictions < 0) | (predictions > 1)).sum()
        if out_of_range > len(predictions) * 0.05:  # More than 5%
            print(f"Warning: {out_of_range} {name} predictions out of [0,1] range ({out_of_range/len(predictions)*100:.1f}%)")
        return out_of_range
    
    check_out_of_range(train_pred, "train")
    check_out_of_range(val_pred, "validation") 
    check_out_of_range(test_pred, "test")
    
    # Clip predictions to valid probability range [0, 1]
    train_pred = np.clip(train_pred, 0.0, 1.0)
    val_pred = np.clip(val_pred, 0.0, 1.0)
    test_pred = np.clip(test_pred, 0.0, 1.0)
    
    # ========================================
    # Calculate regression metrics
    # ========================================
    print("\n" + "=" * 40)
    print("Regression Performance")
    print("=" * 40)
    
    train_rmse = np.sqrt(mean_squared_error(y_train, train_pred))
    train_mae = mean_absolute_error(y_train, train_pred)
    train_r2 = r2_score(y_train, train_pred)
    print(f"Train - RMSE: {train_rmse:.4f}, MAE: {train_mae:.4f}, R²: {train_r2:.4f}")
    
    val_rmse = np.sqrt(mean_squared_error(y_val, val_pred))
    val_mae = mean_absolute_error(y_val, val_pred)
    val_r2 = r2_score(y_val, val_pred)
    print(f"Val   - RMSE: {val_rmse:.4f}, MAE: {val_mae:.4f}, R²: {val_r2:.4f}")
    
    test_rmse = np.sqrt(mean_squared_error(y_test, test_pred))
    test_mae = mean_absolute_error(y_test, test_pred)
    test_r2 = r2_score(y_test, test_pred)
    test_mape = mean_absolute_percentage_error(y_test, test_pred)
    print(f"Test  - RMSE: {test_rmse:.4f}, MAE: {test_mae:.4f}, R²: {test_r2:.4f}, MAPE: {test_mape:.4f}")
    
    # ========================================
    # Calibration analysis
    # ========================================
    print(f"\nCalibration Analysis (predicted vs actual by bin):")
    bins = np.linspace(0, 1, 11)
    for i in range(len(bins)-1):
        mask = (test_pred >= bins[i]) & (test_pred < bins[i+1])
        if mask.sum() > 5:  # At least 5 samples in bin
            actual_mean = y_test[mask].mean()
            pred_mean = test_pred[mask].mean()
            bias = pred_mean - actual_mean
            print(f"  Bin [{bins[i]:.1f}-{bins[i+1]:.1f}]: Pred={pred_mean:.3f}, Actual={actual_mean:.3f}, Bias={bias:+.3f} ({mask.sum()} samples)")
        elif mask.sum() > 0:
            print(f"  Bin [{bins[i]:.1f}-{bins[i+1]:.1f}]: Only {mask.sum()} samples (insufficient for analysis)")
    
    # ========================================
    # Prediction distribution analysis
    # ========================================
    print(f"\nTest Prediction Distribution:")
    print(f"  Min: {test_pred.min():.4f}")
    print(f"  Max: {test_pred.max():.4f}")
    print(f"  Mean: {test_pred.mean():.4f}")
    print(f"  Std: {test_pred.std():.4f}")
    
    # Check for smooth gradients (not discrete jumps)
    unique_preds = len(np.unique(np.round(test_pred, 3)))
    print(f"  Unique predictions (3 decimals): {unique_preds}")
    
    if unique_preds > 50:
        print("  Status: Model produces smooth, continuous predictions")
    else:
        print("  Warning: Model shows some discretization")
    
    # ========================================
    # Feature importance analysis
    # ========================================
    feature_importance = dict(zip(feature_cols, model.feature_importance()))
    print(f"\nFeature Importance:")
    for feature, importance in sorted(feature_importance.items(), key=lambda x: x[1], reverse=True):
        print(f"  {feature}: {importance}")
    
    # ========================================
    # Package and save model
    # ========================================
    model_data = {
        'model_type': 'lightgbm_regression',
        'model': model,
        'feature_names': feature_cols,
        'feature_importances': feature_importance,
        'base_score': np.mean(train_pred),
        'training_metrics': {
            'train_rmse': train_rmse,
            'train_mae': train_mae,
            'train_r2': train_r2,
            'val_rmse': val_rmse,
            'val_mae': val_mae,
            'val_r2': val_r2,
            'test_rmse': test_rmse,
            'test_mae': test_mae,
            'test_r2': test_r2,
            'test_mape': test_mape,
            'cv_rmse_mean': np.mean(cv_scores),
            'cv_rmse_std': np.std(cv_scores)
        },
        'version': '5.0.0_regression',
        'training_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
        'model_info': {
            'algorithm': 'LightGBM Regression',
            'trained_on_enhanced_data': True,
            'data_source': 'Enhanced CSV with continuous targets',
            'feature_count': len(feature_cols),
            'training_samples': len(X_train),
            'objective': 'regression'
        }
    }
    
    # Save model to disk
    model_path = Path('models/hfts_model.pkl')
    model_path.parent.mkdir(exist_ok=True)
    with open(model_path, 'wb') as f:
        pickle.dump(model_data, f)
    
    print(f"\nModel saved to: {model_path}")
    
    # ========================================
    # Evaluate success criteria
    # ========================================
    cv_stable = np.std(cv_scores) < 0.05  # CV scores are stable
    good_performance = test_r2 > 0.3 and test_rmse < 0.2
    smooth_predictions = unique_preds > 50
    low_mape = test_mape < 0.5  # Less than 50% average error
    
    success = cv_stable and good_performance and smooth_predictions and low_mape
    
    print(f"\nSuccess Criteria:")
    print(f"  CV Stable (std < 0.05): {cv_stable} (std = {np.std(cv_scores):.4f})")
    print(f"  Good Performance (R² > 0.3, RMSE < 0.2): {good_performance}")
    print(f"  Smooth Predictions (> 50 unique): {smooth_predictions}")
    print(f"  Low MAPE (< 50%): {low_mape} (MAPE = {test_mape:.1%})")
    
    if success:
        print(f"\nSUCCESS: Model meets all criteria")
        print(f"Summary: R² = {test_r2:.3f}, RMSE = {test_rmse:.3f}, CV = {np.mean(cv_scores):.3f}±{np.std(cv_scores):.3f}")
    else:
        print(f"\nWarning: Model needs improvement - check failed criteria above")
    
    return model, success


def test_smooth_predictions():
    """
    Test that the model produces smooth, continuous predictions across a gradient.
    
    Simulates slider-like behavior where inputs change gradually and checks
    that predictions change smoothly without large jumps.
    
    Returns:
        bool: True if predictions are smooth, False otherwise
    """
    print("\n" + "=" * 60)
    print("Testing Smooth Prediction Behavior")
    print("=" * 60)
    
    # Load the trained model
    model_path = Path('models/hfts_model.pkl')
    with open(model_path, 'rb') as f:
        model_data = pickle.load(f)
    
    model = model_data['model']
    
    # ========================================
    # Create gradient test samples
    # ========================================
    # Generate 20 samples with gradually increasing risk
    test_samples = []
    
    for i in range(20):
        risk_factor = i / 19.0  # Scale from 0.0 to 1.0
        
        # Each feature changes gradually from low-risk to high-risk values
        sample = [
            0.95 - (risk_factor * 0.7),      # bill_payment_consistency
            8.5 - (risk_factor * 6.5),       # farm_efficiency
            35000 - (risk_factor * 33500),   # mpesa_balance
            800 - (risk_factor * 450),       # sacco_score
            0.85 - (risk_factor * 0.7),      # ndvi
            0.1 + (risk_factor * 0.75),      # drought_risk
            60 - (risk_factor * 54),         # account_age
            8.0 - (risk_factor * 7.2),       # farm_size
            400000 - (risk_factor * 370000), # land_value
            200000 - (risk_factor * 185000)  # net_income
        ]
        test_samples.append(sample)
    
    # Get predictions and clip to valid range
    predictions = model.predict(np.array(test_samples))
    predictions = np.clip(predictions, 0.0, 1.0)
    
    # ========================================
    # Display prediction gradient
    # ========================================
    print("\nRisk Level → Model Prediction (Default Probability)")
    print("-" * 60)
    
    for i, pred in enumerate(predictions):
        risk_pct = (i / 19.0) * 100
        print(f"{risk_pct:5.1f}%     →  {pred:.6f}")
    
    # ========================================
    # Analyze smoothness
    # ========================================
    differences = np.diff(predictions)
    max_jump = np.max(np.abs(differences))
    
    print(f"\nSmoothness Analysis:")
    print(f"  Max prediction jump: {max_jump:.6f}")
    print(f"  Mean prediction jump: {np.mean(np.abs(differences)):.6f}")
    
    if max_jump < 0.1:
        print("  Status: Predictions are smooth")
        return True
    else:
        print("  Warning: Some large jumps detected in predictions")
        return False


def main():
    """Main execution function"""
    print("=" * 60)
    print("LightGBM Regression Model Training")
    print("Fixing Binary Prediction Issue")
    print("=" * 60)
    
    # Train regression model
    model, success = train_regression_model()
    
    if success:
        # Test smoothness of predictions
        smooth = test_smooth_predictions()
        
        if smooth:
            print("\nCOMPLETE SUCCESS")
            print("Model now produces smooth, continuous predictions")
            print("Run your slider test again - predictions should be smooth")
        else:
            print("\nModel improved but may need more tuning")
    else:
        print("\nModel training encountered issues")
    
    return success


if __name__ == "__main__":
    main()