import pandas as pd
import numpy as np
from typing import List, Dict
import random

def generate_fraud_emails(count: int = 100) -> List[Dict]:
    """Generate sample fraudulent emails"""
    
    fraud_subjects = [
        "URGENT: Verify Your Account Now!",
        "Congratulations! You Won ${}!",
        "Account Verification Required",
        "Immediate Action Required - Account Suspended",
        "Invoice Payment Overdue",
        "Security Alert: Suspicious Activity Detected",
        "Your Account Will Be Closed",
        "Winner! Claim Your Prize Now",
        "Tax Refund Available - Act Fast",
        "Bank Account Frozen - Verify Identity"
    ]
    
    fraud_senders = [
        "security@suspicious-bank.com",
        "winner@lottery-scam.org",
        "noreply@bank-phishing.net",
        "alerts@fake-paypal.com",
        "billing@company-typo.org",
        "support@amazon-fake.net",
        "notifications@apple-phish.com",
        "service@microsoft-scam.org"
    ]
    
    fraud_content_templates = [
        "Your account has been suspended. Click here to verify immediately or lose access forever!",
        "You are the lucky winner of our international lottery! Send us your bank details to claim your prize.",
        "We need to verify your account details. Please confirm your password and social security number.",
        "Your {} account has been limited. Click the link below to restore access within 24 hours.",
        "Your invoice #{} is overdue. Please download the attached file and pay immediately.",
        "Suspicious activity detected on your account. Verify your identity to prevent closure.",
        "Your tax refund of ${} is ready. Click here to claim it before the deadline.",
        "Congratulations! You've won our grand prize. Provide your banking information to receive your winnings."
    ]
    
    emails = []
    for i in range(count):
        subject = random.choice(fraud_subjects)
        if "{}" in subject:
            subject = subject.format(random.randint(1000, 1000000))
        
        sender = random.choice(fraud_senders)
        
        content = random.choice(fraud_content_templates)
        if "{}" in content:
            content = content.format(random.choice(["PayPal", "Amazon", "Bank", "Apple"]))
        
        emails.append({
            'subject': subject,
            'sender': sender,
            'content': content,
            'is_fraud': 1
        })
    
    return emails

def generate_legitimate_emails(count: int = 100) -> List[Dict]:
    """Generate sample legitimate emails"""
    
    legit_subjects = [
        "Weekly Newsletter - Security Updates",
        "Meeting reminder for tomorrow",
        "Your order has been shipped",
        "Monthly Statement Available",
        "Project Update",
        "Team Building Event Next Week",
        "Software Update Available",
        "Welcome to Our Service",
        "Thank You for Your Purchase",
        "Appointment Confirmation"
    ]
    
    legit_senders = [
        "newsletter@cybersecurity.com",
        "colleague@company.com",
        "orders@amazon.com",
        "statements@chase.com",
        "manager@workplace.com",
        "hr@company.com",
        "support@microsoft.com",
        "notifications@apple.com",
        "service@paypal.com",
        "updates@github.com"
    ]
    
    legit_content_templates = [
        "Here are this week's cybersecurity updates and best practices for staying safe online.",
        "Just a friendly reminder about our team meeting tomorrow at 2 PM in conference room A.",
        "Your recent order #{} has been shipped and will arrive in 2-3 business days.",
        "Your monthly credit card statement is now available in your online account.",
        "Here's the latest update on our Q4 project milestones and upcoming deadlines.",
        "We're excited to announce our team building event next Friday. Please RSVP by Wednesday.",
        "A new software update is available for your device. Update at your convenience.",
        "Welcome to our service! Here's everything you need to know to get started.",
        "Thank you for your recent purchase. We hope you enjoy your new product.",
        "This confirms your appointment on {} at {}. Please arrive 10 minutes early."
    ]
    
    emails = []
    for i in range(count):
        subject = random.choice(legit_subjects)
        sender = random.choice(legit_senders)
        
        content = random.choice(legit_content_templates)
        if "{}" in content:
            if "order" in content:
                content = content.format(f"AMZ{random.randint(100000, 999999)}")
            elif "appointment" in content:
                content = content.format("Monday", "2:00 PM")
        
        emails.append({
            'subject': subject,
            'sender': sender,
            'content': content,
            'is_fraud': 0
        })
    
    return emails

def create_training_dataset(fraud_count: int = 200, legit_count: int = 200) -> pd.DataFrame:
    """Create a balanced training dataset"""
    
    fraud_emails = generate_fraud_emails(fraud_count)
    legit_emails = generate_legitimate_emails(legit_count)
    
    all_emails = fraud_emails + legit_emails
    
    # Shuffle the dataset
    random.shuffle(all_emails)
    
    return pd.DataFrame(all_emails)

if __name__ == "__main__":
    # Generate and save training dataset
    df = create_training_dataset(300, 300)
    df.to_csv("training_data.csv", index=False)
    print(f"Generated training dataset with {len(df)} samples")
    print(f"Fraud distribution: {df['is_fraud'].value_counts().to_dict()}")
