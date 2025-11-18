#!/bin/bash

# CyberBOT Backend Deployment Script for Google Cloud Run
# This script builds and deploys the FastAPI backend to Google Cloud Platform

set -e  # Exit on error

# Configuration
PROJECT_ID="cyberagents-prod"
REGION="us-central1"
SERVICE_NAME="cyberbot-backend"
TOGETHER_API_KEY="391881a8f338d56dbb56757439d718a690ef4db5ebd2380882226a6c567118f1"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   CyberBOT Backend Deployment to Cloud Run        ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════╝${NC}"
echo ""

# Verify we're in the backend directory
if [ ! -f "api.py" ] || [ ! -f "Dockerfile" ]; then
    echo -e "${RED}Error: Please run this script from the backend directory${NC}"
    exit 1
fi

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}Error: gcloud CLI is not installed${NC}"
    echo "Please install it from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

echo -e "${YELLOW}[1/5] Setting GCP project...${NC}"
gcloud config set project $PROJECT_ID

echo ""
echo -e "${YELLOW}[2/5] Building Docker image...${NC}"
gcloud builds submit --tag gcr.io/$PROJECT_ID/$SERVICE_NAME

echo ""
echo -e "${YELLOW}[3/5] Deploying to Cloud Run...${NC}"

# Build environment variables (don't set PORT - Cloud Run sets it automatically)
ENV_VARS="TOGETHER_API_KEY=${TOGETHER_API_KEY}"

gcloud run deploy $SERVICE_NAME \
    --image gcr.io/$PROJECT_ID/$SERVICE_NAME \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --set-env-vars "$ENV_VARS" \
    --port 8080 \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300 \
    --max-instances 10 \
    --min-instances 0 \
    --cpu-boost

echo ""
echo -e "${YELLOW}[4/5] Getting service URL...${NC}"
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME \
    --platform managed \
    --region $REGION \
    --format 'value(status.url)')

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║           Deployment Successful! 🎉                ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}Backend URL: ${SERVICE_URL}${NC}"
echo ""
echo -e "${YELLOW}[5/5] Verifying deployment...${NC}"
echo "You can verify your deployment at:"
echo "  - API Docs: $SERVICE_URL/docs"
echo "  - Health: $SERVICE_URL/health (if implemented)"
echo "  - Cloud Console: https://console.cloud.google.com/run?project=$PROJECT_ID"
echo ""
echo -e "${GREEN}Deployment completed successfully!${NC}"
echo ""
echo -e "${YELLOW}⚠️  IMPORTANT: Update your frontend .env.production with:${NC}"
echo -e "${YELLOW}BACKEND_URL=${SERVICE_URL}${NC}"
