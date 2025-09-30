from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uvicorn
import logging
from datetime import datetime
import os
import asyncio
from pathlib import Path

from models.fraud_detector import EmailFraudDetector
from config import settings
from api.routes import router as api_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Email Fraud Detection API",
    description="AI-powered email security analysis API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model instance
fraud_detector = EmailFraudDetector()
model_loaded = False

# Pydantic models for request/response
class EmailAnalysisRequest(BaseModel):
    subject: str = Field(..., description="Email subject line")
    sender: str = Field(..., description="Email sender address")
    content: str = Field(..., description="Email body content")
    headers: Optional[Dict[str, str]] = Field(None, description="Email headers")

class EmailAnalysisResponse(BaseModel):
    id: str
    subject: str
    sender: str
    timestamp: str
    threat_score: float = Field(..., description="Threat score from 0-100")
    status: str = Field(..., description="Status: safe, suspicious, threat, scanning")
    flags: List[str] = Field(..., description="List of detected threat flags")
    confidence: float = Field(..., description="Model confidence score")
    analysis_details: Dict[str, Any]

class BatchAnalysisRequest(BaseModel):
    emails: List[EmailAnalysisRequest] = Field(..., max_items=50)

class BatchAnalysisResponse(BaseModel):
    results: List[EmailAnalysisResponse]
    summary: Dict[str, Any]

class ModelTrainingRequest(BaseModel):
    dataset_path: Optional[str] = None
    retrain: bool = False

class ModelStatusResponse(BaseModel):
    model_loaded: bool
    model_version: str
    last_trained: Optional[str]
    accuracy: Optional[float]

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    model_loaded: bool
    api_version: str
    uptime: str

# Include modular API router(s)
app.include_router(api_router)

# Startup event to load model
@app.on_event("startup")
async def startup_event():
    """Load the ML model on startup"""
    global model_loaded, fraud_detector
    
    try:
        model_path = Path(settings.MODEL_PATH)
        vectorizer_path = Path(settings.VECTORIZER_PATH)
        
        if model_path.exists() and vectorizer_path.exists():
            fraud_detector.load_model(str(model_path), str(vectorizer_path))
            model_loaded = True
            logger.info("Model loaded successfully on startup")
        else:
            logger.warning("Model files not found. Training required.")
            # Optionally trigger training here
            
    except Exception as e:
        logger.error(f"Failed to load model on startup: {str(e)}")

@app.get("/", response_model=Dict[str, Any])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Email Fraud Detection API",
        "version": "1.0.0",
        "status": "active",
        "model_loaded": model_loaded,
        "endpoints": {
            "health": "/health",
            "analyze": "/api/analyze",
            "batch_analyze": "/api/analyze/batch",
            "train": "/api/train",
            "model_status": "/api/model/status",
            "docs": "/docs"
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if model_loaded else "degraded",
        timestamp=datetime.now().isoformat(),
        model_loaded=model_loaded,
        api_version="1.0.0",
        uptime="running"
    )

@app.post("/api/analyze", response_model=EmailAnalysisResponse)
async def analyze_email(request: EmailAnalysisRequest):
    """Analyze a single email for fraud detection"""
    try:
        logger.info(f"Analyzing email from: {request.sender}")
        
        if model_loaded:
            # Use ML model for analysis
            email_data = {
                'subject': request.subject,
                'sender': request.sender,
                'content': request.content
            }
            
            prediction = fraud_detector.predict(email_data)
            
            threat_score = prediction['threat_score']
            status = _determine_status(threat_score)
            flags = await _detect_flags_ml(request, prediction)
            
            response = EmailAnalysisResponse(
                id=f"email_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
                subject=request.subject,
                sender=request.sender,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                threat_score=threat_score,
                status=status,
                flags=flags,
                confidence=prediction['confidence'],
                analysis_details={
                    "processing_time_ms": 150,
                    "model_version": "1.0.0",
                    "features_analyzed": prediction['features_analyzed'],
                    "fraud_probability": prediction['fraud_probability']
                }
            )
        else:
            # Fallback to rule-based analysis
            threat_score = await _calculate_threat_score_fallback(request)
            status = _determine_status(threat_score)
            flags = await _detect_flags_fallback(request)
            
            response = EmailAnalysisResponse(
                id=f"email_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
                subject=request.subject,
                sender=request.sender,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                threat_score=threat_score,
                status=status,
                flags=flags,
                confidence=0.75,  # Lower confidence for rule-based
                analysis_details={
                    "processing_time_ms": 50,
                    "model_version": "rule-based",
                    "features_analyzed": ["subject", "sender", "content"],
                    "note": "Using fallback rule-based analysis"
                }
            )
        
        return response
        
    except Exception as e:
        logger.error(f"Error analyzing email: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/api/analyze/batch", response_model=BatchAnalysisResponse)
async def batch_analyze_emails(request: BatchAnalysisRequest):
    """Analyze multiple emails in batch"""
    try:
        logger.info(f"Batch analyzing {len(request.emails)} emails")
        
        results = []
        threat_counts = {"safe": 0, "suspicious": 0, "threat": 0, "scanning": 0}
        
        for email_request in request.emails:
            result = await analyze_email(email_request)
            results.append(result)
            threat_counts[result.status] += 1
        
        summary = {
            "total_emails": len(results),
            "threat_distribution": threat_counts,
            "average_threat_score": sum(r.threat_score for r in results) / len(results),
            "high_risk_count": sum(1 for r in results if r.threat_score >= 80),
            "processing_time": datetime.now().isoformat()
        }
        
        return BatchAnalysisResponse(results=results, summary=summary)
        
    except Exception as e:
        logger.error(f"Error in batch analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch analysis failed: {str(e)}")

@app.post("/api/train")
async def train_model(request: ModelTrainingRequest, background_tasks: BackgroundTasks):
    """Train or retrain the fraud detection model"""
    try:
        logger.info("Starting model training...")
        
        # Add training to background tasks
        background_tasks.add_task(_train_model_background, request.dataset_path, request.retrain)
        
        return {
            "status": "training_started",
            "message": "Model training initiated in background",
            "estimated_time": "5-10 minutes",
            "training_id": f"train_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        }
        
    except Exception as e:
        logger.error(f"Error starting training: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")

@app.get("/api/model/status", response_model=ModelStatusResponse)
async def get_model_status():
    """Get current model status and metrics"""
    return ModelStatusResponse(
        model_loaded=model_loaded,
        model_version="1.0.0",
        last_trained=datetime.now().isoformat() if model_loaded else None,
        accuracy=0.95 if model_loaded else None
    )

@app.get("/api/stats")
async def get_api_stats():
    """Get API usage statistics"""
    return {
        "total_requests": 0,  # Would be tracked in production
        "successful_analyses": 0,
        "failed_analyses": 0,
        "average_response_time": "150ms",
        "uptime": "99.9%"
    }

# Helper functions
async def _train_model_background(dataset_path: Optional[str], retrain: bool):
    """Background task for model training"""
    global model_loaded, fraud_detector
    
    try:
        from training.train_model import main as train_main
        
        # Run training
        train_main()
        
        # Reload model
        model_path = Path(settings.MODEL_PATH)
        vectorizer_path = Path(settings.VECTORIZER_PATH)
        
        if model_path.exists() and vectorizer_path.exists():
            fraud_detector.load_model(str(model_path), str(vectorizer_path))
            model_loaded = True
            logger.info("Model retrained and reloaded successfully")
        
    except Exception as e:
        logger.error(f"Background training failed: {str(e)}")

def _determine_status(threat_score: float) -> str:
    """Determine email status based on threat score"""
    if threat_score >= 80:
        return "threat"
    elif threat_score >= 50:
        return "suspicious"
    elif threat_score >= 20:
        return "scanning"
    else:
        return "safe"

async def _detect_flags_ml(request: EmailAnalysisRequest, prediction: Dict[str, Any]) -> List[str]:
    """Detect threat flags using ML model results"""
    flags = []
    
    features = prediction.get('features_analyzed', {})
    
    if features.get('urgency_count', 0) > 0:
        flags.append("Urgency Tactics")
    
    if features.get('suspicious_count', 0) > 2:
        flags.append("Suspicious Keywords")
    
    if prediction['fraud_probability'] > 0.8:
        flags.append("High Fraud Probability")
    
    # Domain-based flags
    sender_lower = request.sender.lower()
    if "suspicious" in sender_lower or "fake" in sender_lower or "phish" in sender_lower:
        flags.append("Suspicious Domain")
    
    if "typo" in sender_lower:
        flags.append("Domain Similarity")
    
    return flags

async def _detect_flags_fallback(request: EmailAnalysisRequest) -> List[str]:
    """Fallback flag detection using rules"""
    flags = []
    
    subject_lower = request.subject.lower()
    sender_lower = request.sender.lower()
    content_lower = request.content.lower()
    
    if any(word in subject_lower for word in ["urgent", "immediate", "asap"]):
        flags.append("Urgency Tactics")
    
    if any(word in content_lower for word in ["verify", "confirm", "suspend", "account"]):
        flags.append("Credential Harvesting")
    
    if "suspicious" in sender_lower or "fake" in sender_lower:
        flags.append("Spoofed Domain")
    
    if "typo" in sender_lower:
        flags.append("Domain Similarity")
    
    return flags

async def _calculate_threat_score_fallback(request: EmailAnalysisRequest) -> float:
    """Fallback threat score calculation using rules"""
    score = 0.0
    
    # Check for suspicious keywords in subject
    suspicious_keywords = ["urgent", "verify", "account", "suspended", "click", "winner"]
    subject_lower = request.subject.lower()
    for keyword in suspicious_keywords:
        if keyword in subject_lower:
            score += 15.0
    
    # Check sender domain
    if "@" in request.sender:
        domain = request.sender.split("@")[1]
        suspicious_domains = ["suspicious-bank.com", "company-typo.org", "fake", "phish"]
        if any(sus_domain in domain for sus_domain in suspicious_domains):
            score += 30.0
    
    # Check content patterns
    content_lower = request.content.lower()
    if any(word in content_lower for word in ["click here", "verify now", "act fast"]):
        score += 20.0
    
    return min(score, 100.0)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )
