import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.pipeline import Pipeline
import joblib
import re
import logging
from typing import Tuple, List, Dict, Any
from datetime import datetime
import os

logger = logging.getLogger(__name__)

class EmailFraudDetector:
    """Email fraud detection model using machine learning"""
    
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.pipeline = None
        self.is_trained = False
        self.feature_names = []
        
    def preprocess_text(self, text: str) -> str:
        """Preprocess email text for feature extraction"""
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\$$\$$,]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def extract_features(self, emails_df: pd.DataFrame) -> pd.DataFrame:
        """Extract features from email data"""
        features_df = emails_df.copy()
        
        # Text preprocessing
        features_df['processed_subject'] = features_df['subject'].apply(self.preprocess_text)
        features_df['processed_content'] = features_df['content'].apply(self.preprocess_text)
        features_df['combined_text'] = features_df['processed_subject'] + ' ' + features_df['processed_content']
        
        # Length features
        features_df['subject_length'] = features_df['subject'].str.len()
        features_df['content_length'] = features_df['content'].str.len()
        
        # Urgency indicators
        urgency_words = ['urgent', 'immediate', 'asap', 'quickly', 'hurry', 'deadline']
        features_df['urgency_count'] = features_df['combined_text'].apply(
            lambda x: sum(1 for word in urgency_words if word in x.lower())
        )
        
        # Suspicious keywords
        suspicious_words = ['verify', 'confirm', 'suspend', 'account', 'click', 'winner', 'prize', 'congratulations']
        features_df['suspicious_count'] = features_df['combined_text'].apply(
            lambda x: sum(1 for word in suspicious_words if word in x.lower())
        )
        
        # Sender domain features
        features_df['sender_domain'] = features_df['sender'].str.extract(r'@([^.]+\.[^.]+)$')[0]
        features_df['sender_has_numbers'] = features_df['sender'].str.contains(r'\d').astype(int)
        
        # Capitalization features
        features_df['subject_caps_ratio'] = features_df['subject'].apply(
            lambda x: sum(1 for c in x if c.isupper()) / len(x) if len(x) > 0 else 0
        )
        
        return features_df
    
    def train(self, training_data: pd.DataFrame) -> Dict[str, Any]:
        """Train the fraud detection model"""
        logger.info("Starting model training...")
        
        # Extract features
        features_df = self.extract_features(training_data)
        
        # Prepare text data for TF-IDF
        text_data = features_df['combined_text'].fillna('')
        
        # Create TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95
        )
        
        # Fit vectorizer and transform text
        text_features = self.vectorizer.fit_transform(text_data)
        
        # Combine with numerical features
        numerical_features = features_df[[
            'subject_length', 'content_length', 'urgency_count', 
            'suspicious_count', 'sender_has_numbers', 'subject_caps_ratio'
        ]].fillna(0)
        
        # Create feature matrix
        from scipy.sparse import hstack
        X = hstack([text_features, numerical_features.values])
        y = features_df['is_fraud'].values
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Train Random Forest model
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            class_weight='balanced'
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Cross-validation
        cv_scores = cross_val_score(self.model, X_train, y_train, cv=5)
        
        self.is_trained = True
        
        training_results = {
            'accuracy': accuracy,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'classification_report': classification_report(y_test, y_pred, output_dict=True),
            'training_samples': len(X_train),
            'test_samples': len(X_test),
            'feature_count': X.shape[1]
        }
        
        logger.info(f"Model training completed. Accuracy: {accuracy:.4f}")
        return training_results
    
    def predict(self, email_data: Dict[str, str]) -> Dict[str, Any]:
        """Predict fraud probability for a single email"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Create DataFrame from single email
        df = pd.DataFrame([email_data])
        
        # Extract features
        features_df = self.extract_features(df)
        
        # Transform text
        text_data = features_df['combined_text'].fillna('')
        text_features = self.vectorizer.transform(text_data)
        
        # Get numerical features
        numerical_features = features_df[[
            'subject_length', 'content_length', 'urgency_count', 
            'suspicious_count', 'sender_has_numbers', 'subject_caps_ratio'
        ]].fillna(0)
        
        # Combine features
        from scipy.sparse import hstack
        X = hstack([text_features, numerical_features.values])
        
        # Make prediction
        fraud_probability = self.model.predict_proba(X)[0][1]  # Probability of fraud
        prediction = self.model.predict(X)[0]
        
        # Get feature importance for explanation
        feature_importance = self.model.feature_importances_
        
        return {
            'fraud_probability': float(fraud_probability),
            'is_fraud': bool(prediction),
            'threat_score': float(fraud_probability * 100),
            'confidence': float(max(self.model.predict_proba(X)[0])),
            'features_analyzed': {
                'subject_length': int(features_df['subject_length'].iloc[0]),
                'content_length': int(features_df['content_length'].iloc[0]),
                'urgency_count': int(features_df['urgency_count'].iloc[0]),
                'suspicious_count': int(features_df['suspicious_count'].iloc[0])
            }
        }
    
    def save_model(self, model_path: str, vectorizer_path: str):
        """Save trained model and vectorizer"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        os.makedirs(os.path.dirname(vectorizer_path), exist_ok=True)
        
        joblib.dump(self.model, model_path)
        joblib.dump(self.vectorizer, vectorizer_path)
        
        logger.info(f"Model saved to {model_path}")
        logger.info(f"Vectorizer saved to {vectorizer_path}")
    
    def load_model(self, model_path: str, vectorizer_path: str):
        """Load trained model and vectorizer"""
        if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
            raise FileNotFoundError("Model or vectorizer file not found")
        
        self.model = joblib.load(model_path)
        self.vectorizer = joblib.load(vectorizer_path)
        self.is_trained = True
        
        logger.info("Model and vectorizer loaded successfully")
