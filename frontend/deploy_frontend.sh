#!/bin/bash

# CyberBOT Frontend Deployment Script for Google Cloud Run
# This script builds and deploys the Streamlit frontend to Google Cloud Platform

set -e  # Exit on error

# Configuration
PROJECT_ID="cyberagents-prod"
REGION="us-central1"
SERVICE_NAME="cyberagent-frontend"

# Backend URLs for production
CYBERBOT_BACKEND_URL="http://127.0.0.1:8000"  # TODO: Update when CyberBOT backend is deployed
GAME_BACKEND_URL="https://cyberagents-389890352310.us-central1.run.app"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   CyberBOT Frontend Deployment to Cloud Run       ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════╝${NC}"
echo ""

# Verify we're in the frontend directory
if [ ! -f "main.py" ] || [ ! -f "Dockerfile" ]; then
    echo -e "${RED}Error: Please run this script from the frontend directory${NC}"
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
gcloud run deploy $SERVICE_NAME \
    --image gcr.io/$PROJECT_ID/$SERVICE_NAME \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --set-env-vars BACKEND_URL=$CYBERBOT_BACKEND_URL,GAME_BACKEND_URL=$GAME_BACKEND_URL \
    --port 8080 \
    --memory 512Mi \
    --cpu 1 \
    --timeout 300 \
    --max-instances 10 \
    --min-instances 0

echo ""
echo -e "${YELLOW}[4/5] Getting service URL...${NC}"
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME \
    --platform managed \
    --region $REGION \
    --format 'value(status.url)')

echo -e "${GREEN}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║           Deployment Successful! 🎉                ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}Frontend URL:          ${SERVICE_URL}${NC}"
echo -e "${GREEN}CyberBOT Backend:      ${CYBERBOT_BACKEND_URL}${NC}"
echo -e "${GREEN}CyberAgents Backend:   ${GAME_BACKEND_URL}${NC}"
echo ""
echo -e "${YELLOW}[5/5] Verifying deployment...${NC}"
echo "You can verify your deployment at:"
echo "  - Service URL: $SERVICE_URL"
echo "  - Cloud Console: https://console.cloud.google.com/run?project=$PROJECT_ID"
echo ""
echo -e "${GREEN}Deployment completed successfully!${NC}"
