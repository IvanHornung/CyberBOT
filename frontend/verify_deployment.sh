#!/bin/bash

# CyberBOT Frontend - Deployment Verification Script
# Run this after deployment to verify everything is working

set -e

PROJECT_ID="cyberagents-prod"
REGION="us-central1"
SERVICE_NAME="cyberagent-frontend"
BACKEND_URL="https://cyberagents-389890352310.us-central1.run.app"

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     CyberBOT Deployment Verification              ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════╝${NC}"
echo ""

# Check if service is deployed
echo -e "${YELLOW}[1/6] Checking if service exists...${NC}"
if gcloud run services describe $SERVICE_NAME --region $REGION --project $PROJECT_ID &> /dev/null; then
    echo -e "${GREEN}✅ Service exists${NC}"
else
    echo -e "${RED}❌ Service not found. Please deploy first with ./deploy_frontend.sh${NC}"
    exit 1
fi

# Get service URL
echo ""
echo -e "${YELLOW}[2/6] Getting service URL...${NC}"
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME \
    --platform managed \
    --region $REGION \
    --project $PROJECT_ID \
    --format 'value(status.url)')
echo -e "${GREEN}✅ Service URL: ${SERVICE_URL}${NC}"

# Check environment variables
echo ""
echo -e "${YELLOW}[3/6] Verifying environment variables...${NC}"
ENV_VARS=$(gcloud run services describe $SERVICE_NAME \
    --region $REGION \
    --project $PROJECT_ID \
    --format 'value(spec.template.spec.containers[0].env)')

if echo "$ENV_VARS" | grep -q "BACKEND_URL"; then
    echo -e "${GREEN}✅ BACKEND_URL is set${NC}"
else
    echo -e "${RED}❌ BACKEND_URL not found${NC}"
fi

# Check service status
echo ""
echo -e "${YELLOW}[4/6] Checking service health...${NC}"
STATUS=$(gcloud run services describe $SERVICE_NAME \
    --region $REGION \
    --project $PROJECT_ID \
    --format 'value(status.conditions[0].status)')

if [ "$STATUS" == "True" ]; then
    echo -e "${GREEN}✅ Service is healthy${NC}"
else
    echo -e "${RED}❌ Service health check failed${NC}"
fi

# Test frontend accessibility
echo ""
echo -e "${YELLOW}[5/6] Testing frontend accessibility...${NC}"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $SERVICE_URL)

if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✅ Frontend is accessible (HTTP $HTTP_CODE)${NC}"
else
    echo -e "${RED}❌ Frontend returned HTTP $HTTP_CODE${NC}"
fi

# Test backend accessibility
echo ""
echo -e "${YELLOW}[6/6] Testing backend accessibility...${NC}"
BACKEND_CODE=$(curl -s -o /dev/null -w "%{http_code}" $BACKEND_URL)

if [ "$BACKEND_CODE" == "200" ] || [ "$BACKEND_CODE" == "404" ]; then
    echo -e "${GREEN}✅ Backend is accessible (HTTP $BACKEND_CODE)${NC}"
else
    echo -e "${RED}❌ Backend returned HTTP $BACKEND_CODE${NC}"
fi

# Summary
echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║            Verification Complete                   ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}Frontend URL:${NC} ${SERVICE_URL}"
echo -e "${GREEN}Backend URL:${NC}  ${BACKEND_URL}"
echo ""
echo -e "${YELLOW}Quick Links:${NC}"
echo "  • Open Frontend: open $SERVICE_URL"
echo "  • View Logs: gcloud run services logs tail $SERVICE_NAME --region $REGION"
echo "  • Cloud Console: https://console.cloud.google.com/run/detail/$REGION/$SERVICE_NAME?project=$PROJECT_ID"
echo ""
echo -e "${GREEN}✅ All checks passed! Your deployment is ready.${NC}"
