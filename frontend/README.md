# CyberBOT Frontend - Quick Start

## 🎯 Two Backend Architecture

This frontend connects to **two different backends**:

1. **CyberBOT Backend** (Chat & Q&A) - Port 8000
   - Login/Signup
   - Chat interface
   - Question answering
   
2. **CyberAgents Backend** (Game) - Port 5000 / Cloud Run
   - Game session management
   - Multi-agent gameplay

## 🔧 Environment Setup

### Local Development

1. Copy the example environment file:
   ```bash
   cp .env.example .env.local
   ```

2. The defaults work for local development:
   ```bash
   BACKEND_URL=http://127.0.0.1:8000          # CyberBOT backend
   GAME_BACKEND_URL=http://127.0.0.1:5000     # CyberAgents backend
   ```

3. Run locally:
   ```bash
   streamlit run main.py
   ```

### Production

The `.env.production` file contains production URLs:
- `BACKEND_URL`: CyberBOT backend (update when deployed)
- `GAME_BACKEND_URL`: https://cyberagents-389890352310.us-central1.run.app

## 🚀 Deploy to Google Cloud Run

```bash
cd frontend
./deploy_frontend.sh
```

That's it! The script handles everything automatically.

## 🔧 What Gets Deployed

- **Service:** Streamlit web application
- **Platform:** Google Cloud Run (serverless)
- **Region:** us-central1
- **Backend:** https://cyberagents-389890352310.us-central1.run.app
- **Access:** Public (no authentication required)

## 📋 Files Created

```
frontend/
├── Dockerfile              # Container definition for Cloud Run
├── requirements.txt        # Python dependencies (frontend-only)
├── deploy_frontend.sh      # Automated deployment script
├── .dockerignore          # Excludes files from Docker build
├── .gcloudignore          # Excludes files from Cloud Build
├── .streamlit/
│   └── config.toml        # Streamlit configuration
└── DEPLOYMENT.md          # Full deployment documentation
```

## 🔄 Code Changes Made

Updated three files to use environment variables for the backend URL:

1. **`pages/access.py`**: Login/Signup page
2. **`pages/chat.py`**: Chat interface
3. **`pages/game.py`**: Game interface

All now use: `API_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000")`

This allows:
- **Local development:** Uses localhost backend
- **Production:** Uses Cloud Run backend URL

## ✅ Pre-Deployment Checklist

Before running `./deploy_frontend.sh`:

- [ ] gcloud CLI installed: `gcloud --version`
- [ ] Authenticated: `gcloud auth login`
- [ ] Project set: `gcloud config set project cyberagents-prod`
- [ ] APIs enabled (script will check this)
- [ ] In frontend directory: `cd frontend`

## 🌐 After Deployment

Your frontend will be available at a URL like:
```
https://cyberagent-frontend-XXXXXXXXX-uc.a.run.app
```

The exact URL will be displayed at the end of the deployment.

## 📊 Monitor Your Deployment

```bash
# View logs
gcloud run services logs tail cyberagent-frontend --region us-central1

# Check service status
gcloud run services describe cyberagent-frontend --region us-central1

# Open in browser
gcloud run services describe cyberagent-frontend \
  --region us-central1 \
  --format 'value(status.url)' | xargs open
```

## 🔄 Update After Changes

Made changes to your code? Just run the deploy script again:

```bash
./deploy_frontend.sh
```

It will rebuild and redeploy automatically.

## 🧪 Test Locally First

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally with local backend
streamlit run main.py

# Or run locally with production backend
export BACKEND_URL=https://cyberagents-389890352310.us-central1.run.app
streamlit run main.py
```

## 💡 Tips

1. **First deployment takes 3-5 minutes** (subsequent deploys are faster)
2. **No downtime** during updates (blue/green deployment)
3. **Scales to zero** when not in use (cost-effective)
4. **Auto-scales** based on traffic
5. **HTTPS included** automatically

## 🆘 Quick Troubleshooting

**Can't connect to backend?**
```bash
# Check environment variable
gcloud run services describe cyberagent-frontend --region us-central1 \
  --format 'value(spec.template.spec.containers[0].env)'

# Test backend is up
curl https://cyberagents-389890352310.us-central1.run.app/health
```

**Deployment failed?**
```bash
# Check build logs
gcloud builds list --limit 5

# View specific build
gcloud builds log [BUILD_ID]
```

**Need more help?**
See `DEPLOYMENT.md` for comprehensive documentation.

---

**Ready to deploy?** Run: `./deploy_frontend.sh`
