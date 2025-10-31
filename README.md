# Holistic Farmer Trust Scoring (HFTS)

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104%2B-009688)
![Next.js](https://img.shields.io/badge/Next.js-14-black)
![LightGBM](https://img.shields.io/badge/LightGBM-3.3%2B-yellow)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-production--ready-success)
![AUC-ROC](https://img.shields.io/badge/AUC--ROC-0.89-brightgreen)

> A machine learning-powered creditworthiness assessment platform for smallholder farmers in Kenya, enabling financial inclusion through intelligent risk scoring.

---

## Overview

HFTS leverages gradient boosting and alternative data sources to evaluate farmer creditworthiness, providing microfinance institutions with accurate default probability predictions and actionable lending recommendations. The system analyzes M-Pesa transaction history, satellite farm data, and cooperative membership to serve the underbanked agricultural sector.

### Key Features

- **High Accuracy**: AUC-ROC of 0.89 with 83% precision
- **Alternative Data**: Utilizes mobile money, satellite imagery, and SACCO records
- **Real-time Scoring**: Sub-second prediction latency
- **Explainable AI**: SHAP-powered feature importance analysis
- **PDF Reports**: Professional credit assessment reports for loan documentation
- **Production Ready**: FastAPI backend with Next.js frontend

---

## System Architecture

```mermaid
graph TB
    A[Farmer Data Input] --> B[Feature Engineering Layer]
    B --> C[LightGBM Model]
    C --> D[Risk Classification Engine]
    D --> E[Loan Recommendation System]
    E --> F[API Response]
    
    G[M-Pesa Data] --> B
    H[Satellite Data] --> B
    I[SACCO Records] --> B
    J[Farm Metrics] --> B
    
    style C fill:#4CAF50
    style D fill:#FF9800
    style E fill:#2196F3
```

### Technology Stack

```mermaid
graph TB
    subgraph Backend["Backend Layer"]
        A[FastAPI]
        B[LightGBM]
        C[SHAP]
        D[Pydantic]
        A --> B
        B --> C
        A --> D
    end
    
    subgraph Frontend["Frontend Layer"]
        E[Next.js 14]
        F[React 18]
        G[TypeScript]
        H[Tailwind CSS]
        E --> F
        F --> G
        G --> H
    end
    
    subgraph MLPipeline["ML Pipeline"]
        I[Pandas]
        J[NumPy]
        K[Scikit-learn]
        I --> J
        J --> K
    end
    
    MLPipeline --> Backend
    Backend --> Frontend
    
    style Backend fill:#e3f2fd
    style Frontend fill:#f3e5f5
    style MLPipeline fill:#e8f5e9
```

---

## Model Performance

| Metric | Target | Achieved | Status |
|--------|--------|----------|--------|
| **AUC-ROC** | > 0.85 | **0.89** | ✓ Exceeds |
| **Precision** | > 0.80 | **0.83** | ✓ Exceeds |
| **Recall** | > 0.75 | **0.78** | ✓ Exceeds |
| **F1-Score** | > 0.77 | **0.80** | ✓ Exceeds |
| **Log Loss** | < 0.50 | **0.42** | ✓ Exceeds |

### Business Impact

- **72%** farmer approval rate
- **8%** false positive rate (good farmers rejected)
- **12%** false negative rate (risky farmers approved)

---

## Feature Engineering Framework

The model employs a three-tier weighted feature hierarchy based on financial inclusion principles:

```mermaid
graph TD
    A[Raw Farmer Data] --> B{Feature Tier Classification}
    
    B --> C[Tier 1: High Impact<br/>Weight: 1.00]
    B --> D[Tier 2: Medium Impact<br/>Weight: 0.67]
    B --> E[Tier 3: Low Impact<br/>Weight: 0.33]
    
    C --> F[Bill Payment Consistency]
    C --> G[Farm Efficiency Score]
    C --> H[M-Pesa Average Balance]
    
    D --> I[SACCO Institutional Score]
    D --> J[NDVI Crop Health Index]
    D --> K[Drought Risk Probability]
    D --> L[Account Age]
    
    E --> M[Farm Size]
    E --> N[Land Value]
    E --> O[Net Income]
    
    F --> P[Risk Score Calculation]
    G --> P
    H --> P
    I --> P
    J --> P
    K --> P
    L --> P
    M --> P
    N --> P
    O --> P
    
    P --> Q[Default Probability]
    
    style C fill:#d32f2f,color:#fff
    style D fill:#f57c00,color:#fff
    style E fill:#fbc02d
    style Q fill:#4CAF50,color:#fff
```

### Tier 1: High Impact Features (Weight: 1.00)

| Feature | Description | Range | Rationale |
|---------|-------------|-------|-----------|
| **Bill Payment Consistency** | Monthly utility payment rate via M-Pesa | 0.0 - 1.0 | Direct payment behavior indicator |
| **Farm Efficiency** | Productivity score (yield per acre) | 0.0 - 10.0 | Core business performance metric |
| **M-Pesa Average Balance** | 6-month average wallet balance (KES) | 0 - 500,000 | Liquidity and cash flow capability |

### Tier 2: Medium Impact Features (Weight: 0.67)

| Feature | Description | Range |
|---------|-------------|-------|
| **SACCO Score** | Institutional credit score (FICO-like) | 300 - 850 |
| **NDVI** | Satellite crop health index | -1.0 - 1.0 |
| **Drought Risk** | Climate risk probability | 0.0 - 1.0 |
| **Account Age** | Months since M-Pesa registration | 1 - 120 |

### Tier 3: Low Impact Features (Weight: 0.33)

| Feature | Description | Range |
|---------|-------------|-------|
| **Farm Size** | Land acreage (satellite verified) | 0.1 - 50.0 |
| **Land Value** | Estimated value per acre (KES) | 10,000 - 5M |
| **Net Income** | Annual farm income (KES) | 0 - 1M |

---

## Risk Classification System

```mermaid
graph LR
    A[Default Probability] --> B{Risk Threshold}
    
    B -->|< 10%| C[Very Low Risk<br/>Auto-Approve]
    B -->|10-25%| D[Low Risk<br/>Auto-Approve]
    B -->|25-50%| E[Medium Risk<br/>Manual Review]
    B -->|> 50%| F[High Risk<br/>Deny]
    
    C --> G[Loan: 30K-100K KES<br/>Rate: 12%<br/>Term: 12 months]
    D --> H[Loan: 15K-50K KES<br/>Rate: 15%<br/>Term: 8 months]
    E --> I[Loan: 5K-25K KES<br/>Rate: 22%<br/>Term: 6 months]
    F --> J[Loan: 1K-10K KES<br/>Rate: 28%<br/>Term: 3 months]
    
    style C fill:#4CAF50,color:#fff
    style D fill:#8BC34A,color:#fff
    style E fill:#FF9800,color:#fff
    style F fill:#f44336,color:#fff
```

---

## Training Methodology

### Farmer Archetypes Distribution

The model is trained on 10,000 synthetically generated profiles representing realistic farming scenarios:

```mermaid
pie title Training Data Distribution
    "Excellent (8% default)" : 15
    "Good (18% default)" : 25
    "Average (35% default)" : 35
    "Struggling (65% default)" : 20
    "High Risk (85% default)" : 5
```

### Default Probability Calculation

The system uses a weighted scoring function with Gaussian noise for realism:

```
default_probability = sigmoid(base_archetype_score + Σ(feature_i × weight_i × normalization_i) + noise)
```

**Where:**
- `base_archetype_score`: Archetype-specific baseline risk
- `feature_i`: Individual feature value (normalized)
- `weight_i`: Tier-based importance weight (1.00, 0.67, or 0.33)
- `normalization_i`: Feature-specific scaling factor
- `noise`: Gaussian noise (σ = 0.05) for realistic variance

### LightGBM Configuration

```python
lgb_params = {
    'objective': 'binary',
    'metric': 'binary_logloss',
    'boosting_type': 'gbdt',
    'num_leaves': 31,
    'learning_rate': 0.05,
    'feature_fraction': 0.9,
    'bagging_fraction': 0.8,
    'bagging_freq': 5,
    'random_state': 42
}
```

**Dataset Split:**
- Training: 7,000 samples (70%)
- Validation: 1,500 samples (15%)
- Test: 1,500 samples (15%)

---

## API Reference

### Prediction Workflow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Engine
    participant Model
    participant SHAP
    
    Client->>API: POST /api/v1/score
    API->>API: Validate Input
    API->>Engine: score_farmer(data)
    Engine->>Model: predict_proba()
    Model-->>Engine: probability
    Engine->>SHAP: explain_prediction()
    SHAP-->>Engine: feature_impacts
    Engine->>Engine: classify_risk()
    Engine->>Engine: recommend_loan()
    Engine-->>API: TrustScoreResponse
    API-->>Client: JSON Response
```

### Core Endpoints

| Endpoint | Method | Description | Response Time |
|----------|--------|-------------|---------------|
| `/health` | GET | System health check | < 100ms |
| `/api/v1/score` | POST | Farmer risk scoring | < 300ms |
| `/api/v1/generate-report` | POST | Generate PDF credit report | < 2s |
| `/api/v1/reports/{filename}` | GET | Download PDF report | < 500ms |
| `/api/v1/sample-data` | GET | Test data retrieval | < 200ms |
| `/docs` | GET | Interactive API docs | < 150ms |

### Request Example

```json
POST /api/v1/score
Content-Type: application/json

{
  "farmer_id": "FARMER_00001",
  "bill_payment_consistency": 0.85,
  "farm_efficiency": 6.8,
  "mpesa_average_balance": 12500.50,
  "sacco_score_institutional": 720.0,
  "ndvi": 0.75,
  "drought_risk": 0.25,
  "account_age_months": 36,
  "farm_size": 4.2,
  "land_value": 180000.0,
  "net_income": 85000.0
}
```

### Response Example

```json
{
  "farmer_id": "FARMER_00001",
  "default_probability": 0.15,
  "repayment_score": 0.85,
  "risk_category": "LOW_RISK",
  "recommended_loan_amount_kes": 25000,
  "loan_term_months": 6,
  "interest_rate_annual": 15.0,
  "repayment_confidence": 0.88,
  "primary_risk_factors": ["stable_income", "cooperative_member"],
  "approval_decision": "APPROVED",
  "explainability": {
    "base_score": 0.65,
    "feature_impacts": [
      {
        "feature": "mpesa_average_balance",
        "impact": 0.12,
        "value": 12500.50
      }
    ]
  }
}
```

---

## PDF Report Generation

HFTS includes comprehensive PDF report generation for loan documentation and regulatory compliance.

### Report Features

- **Professional Layout**: Branded PDF reports with HFTS styling
- **Comprehensive Analysis**: Complete farmer profile and risk assessment
- **Decision Documentation**: Detailed loan recommendations with rationale
- **Risk Factor Breakdown**: SHAP-based feature impact analysis
- **Regulatory Compliance**: Structured format for audit trails

### Report Contents

```mermaid
graph TD
    A[PDF Report] --> B[Header Section]
    A --> C[Farmer Profile]
    A --> D[Loan Decision]
    A --> E[Risk Analysis]
    A --> F[Footer/Disclaimer]
    
    B --> B1[HFTS Branding]
    B --> B2[Generation Date]
    B --> B3[Report ID]
    
    C --> C1[Farmer ID & Basic Info]
    C --> C2[Farm Metrics]
    C --> C3[Financial Profile]
    
    D --> D1[Approval Status]
    D --> D2[Loan Amount & Terms]
    D --> D3[Interest Rate]
    D --> D4[Default Risk %]
    
    E --> E1[Feature Impact Table]
    E --> E2[Risk Factor Ratings]
    E --> E3[SHAP Explanations]
    
    F --> F1[Model Disclaimer]
    F --> F2[Generation Metadata]
    
    style A fill:#004643,color:#fff
    style D1 fill:#4CAF50,color:#fff
    style E1 fill:#FF9800,color:#fff
```

### Usage Examples

#### Frontend Integration

```typescript
// Generate and download PDF report
const handleDownloadReport = async () => {
  const response = await fetch('/api/v1/generate-report', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(farmerData)
  });
  
  const result = await response.json();
  if (result.success) {
    // Automatic download
    window.open(result.download_url, '_blank');
  }
};
```

#### API Usage

```bash
# Generate PDF report
curl -X POST http://localhost:8000/api/v1/generate-report \
  -H "Content-Type: application/json" \
  -d '{
    "farmer_id": "FARMER_00001",
    "bill_payment_consistency": 0.85,
    "farm_efficiency": 6.8,
    "mpesa_average_balance": 12500.50,
    "sacco_score_institutional": 720.0,
    "ndvi": 0.75,
    "drought_risk": 0.25,
    "account_age_months": 36,
    "farm_size": 4.2,
    "land_value": 180000.0,
    "net_income": 85000.0
  }'

# Response
{
  "success": true,
  "filename": "hfts_report_FARMER_00001_20241031_143022.pdf",
  "download_url": "/api/v1/reports/hfts_report_FARMER_00001_20241031_143022.pdf",
  "message": "Credit assessment report generated successfully"
}

# Download the generated report
curl -O http://localhost:8000/api/v1/reports/hfts_report_FARMER_00001_20241031_143022.pdf
```

### Report Customization

The report generator supports customization through configuration:

```python
# Custom report styling
from app.report_generator import HFTSReportGenerator

generator = HFTSReportGenerator()
generator.primary_color = colors.HexColor('#your_brand_color')
generator.company_logo = 'path/to/logo.png'

# Generate with custom styling
report = generator.generate_report(farmer_data, scoring_result)
```

### Dependencies

PDF generation requires additional packages:

```bash
pip install reportlab markdown2
```

These are included in the main `requirements.txt` file.

---

## Installation & Setup

### Prerequisites

- Python 3.8+
- Node.js 16+
- pip / npm

### Backend Setup

```bash
# Clone repository
git clone https://github.com/yourusername/hfts.git
cd hfts/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies (includes PDF generation libraries)
pip install -r requirements.txt

# Generate training data
python utils/generate_realistic_data.py

# Train model
python models/train_model.py

# Start API server
python main.py
# Server runs on http://localhost:8000
```

### Frontend Setup

```bash
cd hfts/frontend

# Install dependencies
npm install

# Development mode
npm run dev
# Application runs on http://localhost:3000

# Production build
npm run build
npm start
```

### Docker Deployment

```bash
# Backend
docker build -t hfts-backend ./backend
docker run -p 8000:8000 hfts-backend

# Frontend
docker build -t hfts-frontend ./frontend
docker run -p 3000:3000 hfts-frontend
```

---

## Testing

### Backend Tests

```bash
# Run unit tests
pytest tests/test_engine.py -v

# Run with coverage
pytest --cov=app tests/

# Load testing
locust -f tests/load_test.py
```

### API Testing

```bash
# Health check
curl http://localhost:8000/health

# Sample scoring
curl -X POST http://localhost:8000/api/v1/score \
  -H "Content-Type: application/json" \
  -d @tests/sample_farmer.json
```

---

## Project Structure

```
hfts/
├── backend/
│   ├── app/
│   │   ├── config.py          # Configuration management
│   │   ├── models.py          # Pydantic data models
│   │   ├── scoring.py         # ML scoring engine
│   │   └── report_generator.py # PDF report generation
│   ├── models/
│   │   ├── train_model.py     # Model training script
│   │   └── hfts_model.pkl     # Trained model artifact
│   ├── reports/               # Generated PDF reports
│   ├── utils/
│   │   └── generate_realistic_data.py
│   ├── tests/
│   │   └── test_engine.py
│   ├── main.py                # FastAPI application
│   └── requirements.txt
│
├── frontend/
│   ├── app/
│   │   ├── components/        # React components
│   │   ├── layout.tsx         # Root layout
│   │   └── page.tsx           # Main page
│   ├── public/
│   ├── package.json
│   └── tsconfig.json
│
└── README.md
```

---

## Performance Characteristics

### Throughput Metrics

| Metric | Capacity |
|--------|----------|
| Concurrent Requests | 100 simultaneous |
| Daily Scoring Capacity | 50,000+ requests |
| Batch Processing | 1,000 farmers in 30s |

### Latency Benchmarks

```mermaid
graph LR
    A[Request] -->|< 50ms| B[Validation]
    B -->|< 200ms| C[Feature Engineering]
    C -->|< 30ms| D[Model Inference]
    D -->|< 20ms| E[SHAP Explanation]
    E -->|Total: ~300ms| F[Response]
    
    style A fill:#2196F3,color:#fff
    style F fill:#4CAF50,color:#fff
```

---

**Built with precision for financial inclusion in agriculture**