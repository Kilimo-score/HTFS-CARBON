"""
HFTS Backend API - Main FastAPI Application
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from app.models import FarmerInput, TrustScoreResponse, HealthResponse
from app.scoring import get_engine, HFTSEngine
from app.report_generator import get_report_generator, HFTSReportGenerator
from app.config import MODEL_FEATURES, MODEL_FILE_PATH
import os
from pathlib import Path

# Initialize FastAPI application
app = FastAPI(
    title="HFTS Backend API",
    description="Machine learning-powered creditworthiness assessment system for farmers",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup event to check model availability
@app.on_event("startup")
async def startup_event():
    """Check model availability at startup"""
    print("Checking model availability...")
    
    # Check if model file exists
    if not MODEL_FILE_PATH.exists():
        print(f"Model file not found: {MODEL_FILE_PATH}")
        print("Run: python models/train_model.py to train the model")
        return
    
    # Try to initialize the engine
    try:
        engine = get_engine()
        if engine.is_initialized:
            print(f"Model loaded successfully from: {MODEL_FILE_PATH}")
            print(f"Model type: {getattr(engine.model_data, 'get', lambda x, y: 'Unknown')('model_type', 'Unknown')}")
            if hasattr(engine, 'model_data') and engine.model_data:
                model_info = engine.model_data.get('model_info', {})
                print(f"Algorithm: {model_info.get('algorithm', 'Unknown')}")
                print(f"Trained on enhanced data: {model_info.get('trained_on_enhanced_data', False)}")
        else:
            print("Model failed to initialize")
            print("Check model file format and try retraining")
    except Exception as e:
        print(f"Model loading error: {e}")
        print("Try running: python models/train_model.py")

# Engine will be initialized on first request

@app.get("/")
async def root():
    """API information and available endpoints"""
    return {
        "message": "HFTS Backend API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "score": "/api/v1/score",
            "generate_report": "/api/v1/generate-report",
            "download_report": "/api/v1/reports/{filename}",
            "sample_data": "/api/v1/sample-data",
            "docs": "/docs"
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """System health check endpoint"""
    engine = get_engine()
    
    model_status = "loaded" if engine.is_initialized else "not_loaded"
    model_path = str(engine.model_path) if engine.model_path else "not_configured"
    
    # Get additional model info if available
    model_info = {}
    if engine.is_initialized and hasattr(engine, 'model_data') and engine.model_data:
        model_info = engine.model_data.get('model_info', {})
    
    return HealthResponse(
        status="healthy" if engine.is_initialized else "degraded",
        service="HFTS Backend API",
        model_status=model_status,
        model_path=model_path,
        features_available=MODEL_FEATURES,
        last_model_load=model_info.get('training_date', 'unknown') if engine.is_initialized else "failed"
    )

@app.post("/api/v1/score", response_model=TrustScoreResponse)
async def score_farmer(farmer_data: FarmerInput, engine: HFTSEngine = Depends(get_engine)):
    """Score individual farmer for creditworthiness assessment"""
    if not engine.is_initialized:
        raise HTTPException(status_code=503, detail="Scoring engine not available")
    
    try:
        result = engine.score_farmer(farmer_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scoring failed: {str(e)}")

@app.get("/api/v1/sample-data")
async def get_sample_data():
    """Get sample farmer data for testing"""
    return {
        "message": "Sample data is available in the frontend interface",
        "description": "Use the frontend sample buttons to test different risk profiles",
        "frontend_url": "http://localhost:3000"
    }

@app.post("/api/v1/generate-report")
async def generate_report(
    farmer_data: FarmerInput, 
    engine: HFTSEngine = Depends(get_engine),
    report_gen: HFTSReportGenerator = Depends(get_report_generator)
):
    """Generate PDF credit assessment report for farmer"""
    if not engine.is_initialized:
        raise HTTPException(status_code=503, detail="Scoring engine not available")
    
    try:
        # Get scoring result
        result = engine.score_farmer(farmer_data)
        
        # Generate PDF report
        report_result = report_gen.generate_report(farmer_data, result)
        
        if report_result["success"]:
            return {
                "success": True,
                "filename": report_result["filename"],
                "download_url": report_result["download_url"],
                "message": report_result["message"]
            }
        else:
            raise HTTPException(status_code=500, detail=report_result["message"])
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")

@app.get("/api/v1/reports/{filename}")
async def download_report(filename: str):
    """Download generated PDF report"""
    reports_dir = Path(__file__).parent / 'reports'
    file_path = reports_dir / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    
    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type='application/pdf'
    )



if __name__ == "__main__":
    import uvicorn
    print("Starting HFTS Backend API...")
    print("URL: http://localhost:8000")
    print("Docs: http://localhost:8000/docs")
    print("Sample: http://localhost:8000/api/v1/sample-data")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)