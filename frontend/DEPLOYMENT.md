# CyberBOT Frontend Deployment Guide

This guide covers deploying the CyberBOT Streamlit frontend to Google Cloud Run.

## 📋 Prerequisites

1. **Google Cloud SDK** installed and configured
   ```bash
   # Install gcloud CLI
   # macOS:
   brew install --cask google-cloud-sdk
   
   # Or download from: https://cloud.google.com/sdk/docs/install
   ```

2. **Authentication**
   ```bash
   gcloud auth login
   gcloud auth configure-docker
   ```

3. **Enable Required APIs**
   ```bash
   gcloud services enable run.googleapis.com
   gcloud services enable cloudbuild.googleapis.com
   gcloud services enable containerregistry.googleapis.com
   ```

## 🚀 Quick Deployment

### Option 1: Automated Deployment (Recommended)

```bash
cd frontend
./deploy_frontend.sh
```

The script will:
- ✅ Build the Docker image using Google Cloud Build
- ✅ Deploy to Cloud Run with proper configuration
- ✅ Set environment variables (BACKEND_URL)
- ✅ Configure public access (no authentication)
- ✅ Display your frontend URL

### Option 2: Manual Deployment

If you prefer to deploy manually:

```bash
# Navigate to frontend directory
cd frontend

# Set your project
gcloud config set project cyberagents-prod

# Build the Docker image
gcloud builds submit --tag gcr.io/cyberagents-prod/cyberagent-frontend

# Deploy to Cloud Run
gcloud run deploy cyberagent-frontend \
  --image gcr.io/cyberagents-prod/cyberagent-frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars BACKEND_URL=https://cyberagents-389890352310.us-central1.run.app \
  --port 8080 \
  --memory 512Mi \
  --cpu 1 \
  --timeout 300 \
  --max-instances 10 \
  --min-instances 0
```

## 🔧 Configuration

### Environment Variables

The frontend uses the following environment variable:

| Variable | Description | Default (Local) | Production Value |
|----------|-------------|-----------------|------------------|
| `BACKEND_URL` | URL of the backend API | `http://127.0.0.1:8000` | `https://cyberagents-389890352310.us-central1.run.app` |

### Backend API Endpoints Used

The frontend communicates with these backend endpoints:

**Authentication & Chat:**
- `POST /login` - User authentication
- `POST /register` - User registration
- `POST /query` - Chat queries
- `GET /questions/{user_id}` - Get chat history
- `POST /questions/` - Store Q&A pairs

**Game Session:**
- `POST /game/session/start` - Start new game session
- `POST /game/session/{id}/next` - Advance game session
- `POST /game/session/{id}/user-turn` - Handle user input
- `GET /game/session/{id}/history` - Get session history
- `DELETE /game/session/{id}/cleanup` - Cleanup session

## 📁 Project Structure

```
frontend/
├── main.py                 # Main entry point (home page)
├── pages/
│   ├── access.py          # Login/Signup page
│   ├── chat.py            # Chat interface
│   └── game.py            # Game interface
├── assets/                # Images and static files
│   ├── asu_logo.png
│   ├── asu_logo2.png
│   ├── dmml-black.png
│   ├── dmml-white.png
│   └── dmml.png
├── Dockerfile             # Container configuration
├── requirements.txt       # Python dependencies
├── .dockerignore         # Files to exclude from Docker
├── .gcloudignore         # Files to exclude from Cloud Build
├── deploy_frontend.sh    # Deployment script
└── DEPLOYMENT.md         # This file
```

## 🔍 Testing Locally

Before deploying, test locally:

```bash
cd frontend

# Install dependencies
pip install -r requirements.txt

# Run locally (connects to local backend by default)
streamlit run main.py

# Test with production backend
export BACKEND_URL=https://cyberagents-389890352310.us-central1.run.app
streamlit run main.py
```

## 🐳 Docker Testing

Test the Docker container locally before deploying:

```bash
cd frontend

# Build the image
docker build -t cyberagent-frontend .

# Run locally
docker run -p 8080:8080 \
  -e BACKEND_URL=https://cyberagents-389890352310.us-central1.run.app \
  cyberagent-frontend

# Open http://localhost:8080 in your browser
```

## 📊 Monitoring & Logs

### View Logs
```bash
# Real-time logs
gcloud run services logs tail cyberagent-frontend --region us-central1

# Recent logs
gcloud run services logs read cyberagent-frontend --region us-central1 --limit 100
```

### View Metrics
Visit the Cloud Console:
https://console.cloud.google.com/run/detail/us-central1/cyberagent-frontend/metrics?project=cyberagents-prod

## 🔄 Updating the Deployment

To update after making changes:

```bash
cd frontend
./deploy_frontend.sh
```

The script will rebuild and redeploy automatically. Cloud Run uses blue/green deployment, so there's no downtime.

## ⚙️ Configuration Options

### Scaling Configuration

Current settings:
- **Min instances:** 0 (scales to zero when not in use - saves cost)
- **Max instances:** 10
- **Memory:** 512Mi
- **CPU:** 1
- **Timeout:** 300 seconds (5 minutes)

To adjust scaling:

```bash
gcloud run services update cyberagent-frontend \
  --region us-central1 \
  --min-instances 1 \
  --max-instances 20 \
  --memory 1Gi \
  --cpu 2
```

### Custom Domain (Optional)

To use a custom domain:

```bash
# Map domain
gcloud run domain-mappings create \
  --service cyberagent-frontend \
  --domain cyberbot.yourdomain.com \
  --region us-central1
```

## 🔒 CORS Configuration

The backend must allow CORS requests from your frontend URL. Make sure your backend has:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://cyberagent-frontend-*.run.app",  # Your frontend URL
        "http://localhost:8501",  # Local development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🛠️ Troubleshooting

### Issue: Backend connection fails

**Solution:** Check if BACKEND_URL is set correctly:
```bash
gcloud run services describe cyberagent-frontend \
  --region us-central1 \
  --format 'value(spec.template.spec.containers[0].env)'
```

Update if needed:
```bash
gcloud run services update cyberagent-frontend \
  --region us-central1 \
  --set-env-vars BACKEND_URL=https://cyberagents-389890352310.us-central1.run.app
```

### Issue: Port mismatch error

**Solution:** Streamlit must run on port 8080 for Cloud Run. The Dockerfile is already configured correctly.

### Issue: Container fails to start

**Solution:** Check the logs:
```bash
gcloud run services logs read cyberagent-frontend --region us-central1 --limit 50
```

### Issue: Assets not loading

**Solution:** Verify all assets are in the `assets/` directory and paths are relative.

## 💰 Cost Estimation

Cloud Run pricing (as of 2024):
- **Free tier:** 2 million requests/month
- **CPU:** $0.00002400/vCPU-second
- **Memory:** $0.00000250/GiB-second
- **Requests:** $0.40/million requests

With min-instances=0, you only pay when the service is actively handling requests.

**Estimated monthly cost for low-medium traffic:** $5-20/month

## 📝 Notes

1. **Session State:** Streamlit maintains session state in-memory. With Cloud Run's scaling, sessions are container-specific.

2. **File Uploads:** If you add file upload features, consider using Cloud Storage for persistence.

3. **Database:** The backend handles all database connections. The frontend is stateless.

4. **Security:** Currently allows unauthenticated access. Add Cloud IAM or Identity-Aware Proxy for additional security if needed.

## 🔗 Useful Links

- **GCP Console:** https://console.cloud.google.com/run?project=cyberagents-prod
- **Cloud Run Documentation:** https://cloud.google.com/run/docs
- **Streamlit Documentation:** https://docs.streamlit.io
- **Container Registry:** https://console.cloud.google.com/gcr/images/cyberagents-prod

## ✅ Post-Deployment Checklist

- [ ] Verify frontend loads at the Cloud Run URL
- [ ] Test login/signup functionality
- [ ] Test chat interface with backend
- [ ] Test game interface
- [ ] Verify all images/assets load correctly
- [ ] Check browser console for errors
- [ ] Monitor logs for any backend connection issues
- [ ] Test on mobile devices (Streamlit is responsive)

## 🆘 Support

If you encounter issues:
1. Check the logs: `gcloud run services logs read cyberagent-frontend --region us-central1`
2. Verify backend is running: `curl https://cyberagents-389890352310.us-central1.run.app/health`
3. Check Cloud Console for deployment status
4. Verify environment variables are set correctly

---

**Last Updated:** November 2024  
**Maintainer:** CyberBOT Team  
**Version:** 1.0
