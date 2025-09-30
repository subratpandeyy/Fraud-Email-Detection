import pandas as pd
import numpy as np
import logging
from pathlib import Path
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from models.fraud_detector import EmailFraudDetector
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_sample_dataset() -> pd.DataFrame:
    """Create a sample training dataset for email fraud detection"""
    
    # Fraudulent emails
    fraud_emails = [
        {
            'subject': 'URGENT: Verify Your Account Now!',
            'sender': 'security@suspicious-bank.com',
            'content': 'Your account has been suspended. Click here to verify immediately or lose access forever!',
            'is_fraud': 1
        },
        {
            'subject': 'Congratulations! You Won $1,000,000!',
            'sender': 'winner@lottery-scam.org',
            'content': 'You are the lucky winner of our international lottery! Send us your bank details to claim your prize.',
            'is_fraud': 1
        },
        {
            'subject': 'Account Verification Required',
            'sender': 'noreply@bank-phishing.net',
            'content': 'We need to verify your account details. Please confirm your password and social security number.',
            'is_fraud': 1
        },
        {
            'subject': 'Immediate Action Required - Account Suspended',
            'sender': 'alerts@fake-paypal.com',
            'content': 'Your PayPal account has been limited. Click the link below to restore access within 24 hours.',
            'is_fraud': 1
        },
        {
            'subject': 'Invoice Payment Overdue',
            'sender': 'billing@company-typo.org',
            'content': 'Your invoice #12345 is overdue. Please download the attached file and pay immediately.',
            'is_fraud': 1
        }
    ]
    
    # Legitimate emails
    legitimate_emails = [
        {
            'subject': 'Weekly Newsletter - Security Updates',
            'sender': 'newsletter@cybersecurity.com',
            'content': 'Here are this week\'s cybersecurity updates and best practices for staying safe online.',
            'is_fraud': 0
        },
        {
            'subject': 'Meeting reminder for tomorrow',
            'sender': 'colleague@company.com',
            'content': 'Just a friendly reminder about our team meeting tomorrow at 2 PM in conference room A.',
            'is_fraud': 0
        },
        {
            'subject': 'Your order has been shipped',
            'sender': 'orders@amazon.com',
            'content': 'Your recent order #AMZ123456 has been shipped and will arrive in 2-3 business days.',
            'is_fraud': 0
        },
        {
            'subject': 'Monthly Statement Available',
            'sender': 'statements@chase.com',
            'content': 'Your monthly credit card statement is now available in your online account.',
            'is_fraud': 0
        },
        {
            'subject': 'Project Update',
            'sender': 'manager@workplace.com',
            'content': 'Here\'s the latest update on our Q4 project milestones and upcoming deadlines.',
            'is_fraud': 0
        }
    ]
    
    # Create more samples by variations
    all_emails = fraud_emails + legitimate_emails
    
    # Add variations to increase dataset size
    variations = []
    for email in all_emails:
        for i in range(10):  # Create 10 variations of each
            variation = email.copy()
            # Add slight variations to content
            if i > 0:
                variation['content'] += f' Additional text variation {i}.'
            variations.append(variation)
    
    return pd.DataFrame(variations)

def main():
    """Main training function"""
    logger.info("Starting email fraud detection model training...")
    
    # Create or load dataset
    dataset_path = Path(settings.DATASET_PATH)
    
    if dataset_path.exists():
        logger.info(f"Loading dataset from {dataset_path}")
        df = pd.read_csv(dataset_path)
    else:
        logger.info("Creating sample dataset...")
        df = create_sample_dataset()
        
        # Save dataset
        dataset_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(dataset_path, index=False)
        logger.info(f"Sample dataset saved to {dataset_path}")
    
    logger.info(f"Dataset shape: {df.shape}")
    logger.info(f"Fraud distribution: {df['is_fraud'].value_counts().to_dict()}")
    
    # Initialize and train model
    detector = EmailFraudDetector()
    
    try:
        training_results = detector.train(df)
        
        logger.info("Training Results:")
        logger.info(f"Accuracy: {training_results['accuracy']:.4f}")
        logger.info(f"Cross-validation mean: {training_results['cv_mean']:.4f} (+/- {training_results['cv_std']:.4f})")
        logger.info(f"Training samples: {training_results['training_samples']}")
        logger.info(f"Test samples: {training_results['test_samples']}")
        
        # Save model
        model_path = Path(settings.MODEL_PATH)
        vectorizer_path = Path(settings.VECTORIZER_PATH)
        
        model_path.parent.mkdir(parents=True, exist_ok=True)
        vectorizer_path.parent.mkdir(parents=True, exist_ok=True)
        
        detector.save_model(str(model_path), str(vectorizer_path))
        
        # Test prediction
        test_email = {
            'subject': 'URGENT: Verify Your Account Now!',
            'sender': 'security@suspicious-bank.com',
            'content': 'Your account has been suspended. Click here to verify immediately!'
        }
        
        prediction = detector.predict(test_email)
        logger.info(f"Test prediction: {prediction}")
        
        logger.info("Model training completed successfully!")
        
    except Exception as e:
        logger.error(f"Training failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()
