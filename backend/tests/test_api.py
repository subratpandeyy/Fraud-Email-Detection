import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_root_endpoint():
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Email Fraud Detection API"
    assert "version" in data

def test_health_endpoint():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "timestamp" in data

def test_analyze_email():
    """Test email analysis endpoint"""
    email_data = {
        "subject": "Test Email",
        "sender": "test@example.com",
        "content": "This is a test email content."
    }
    
    response = client.post("/api/analyze", json=email_data)
    assert response.status_code == 200
    
    data = response.json()
    assert "threat_score" in data
    assert "status" in data
    assert "flags" in data
    assert data["subject"] == email_data["subject"]

def test_analyze_suspicious_email():
    """Test analysis of suspicious email"""
    email_data = {
        "subject": "URGENT: Verify Your Account Now!",
        "sender": "security@suspicious-bank.com",
        "content": "Your account has been suspended. Click here to verify immediately!"
    }
    
    response = client.post("/api/analyze", json=email_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["threat_score"] > 50  # Should be flagged as suspicious
    assert data["status"] in ["suspicious", "threat"]

def test_batch_analysis():
    """Test batch email analysis"""
    emails = [
        {
            "subject": "Meeting reminder",
            "sender": "colleague@company.com",
            "content": "Don't forget about our meeting tomorrow."
        },
        {
            "subject": "URGENT: Account Verification",
            "sender": "phishing@fake.com",
            "content": "Click here to verify your account immediately!"
        }
    ]
    
    response = client.post("/api/analyze/batch", json={"emails": emails})
    assert response.status_code == 200
    
    data = response.json()
    assert "results" in data
    assert "summary" in data
    assert len(data["results"]) == 2

def test_model_status():
    """Test model status endpoint"""
    response = client.get("/api/model/status")
    assert response.status_code == 200
    
    data = response.json()
    assert "model_loaded" in data
    assert "model_version" in data

if __name__ == "__main__":
    pytest.main([__file__])
