#!/bin/bash

# Production deployment script

set -e

ENVIRONMENT=${1:-production}
VERSION=${2:-latest}

echo "🚀 Deploying Email Fraud Detection System to $ENVIRONMENT..."

# Pull latest images
echo "📥 Pulling latest images..."
docker pull ghcr.io/your-org/email-fraud-detection-frontend:$VERSION
docker pull ghcr.io/your-org/email-fraud-detection-backend:$VERSION

# Update docker-compose with new images
echo "🔄 Updating services..."
docker-compose pull
docker-compose up -d

# Wait for services
echo "⏳ Waiting for services to be ready..."
sleep 30

# Health checks
echo "🏥 Running health checks..."
if curl -f http://localhost:8000/health; then
    echo "✅ Backend deployment successful"
else
    echo "❌ Backend deployment failed"
    exit 1
fi

if curl -f http://localhost/; then
    echo "✅ Frontend deployment successful"
else
    echo "❌ Frontend deployment failed"
    exit 1
fi

echo "🎉 Deployment to $ENVIRONMENT completed successfully!"
