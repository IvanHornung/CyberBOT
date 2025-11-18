# 🎯 CyberBOT Backend - Deployment Summary

## ✅ Created Files

### Configuration Files
- ✅ `requirements.txt` - Python dependencies (FastAPI, SQLAlchemy, FAISS, etc.)
- ✅ `Dockerfile` - Container configuration for Cloud Run
- ✅ `.dockerignore` - Excludes unnecessary files from Docker build
- ✅ `.gcloudignore` - Excludes unnecessary files from Cloud Build

### Deployment
- ✅ `deploy_backend.sh` - **One-click deployment script** 🚀
- ✅ `BACKEND_DEPLOYMENT.md` - Complete deployment documentation

## 📊 Deployment Configuration

| Setting | Value | Notes |
|---------|-------|-------|
| **Service Name** | `cyberbot-backend` | Your Cloud Run service |
| **Region** | `us-central1` | Same as game backend |
| **Port** | `8080` | Cloud Run requirement |
| **Memory** | `2Gi` | Needed for ML models (FAISS, sentence transformers) |
| **CPU** | `2` | 2 vCPUs for better performance |
| **Timeout** | `300s` | 5 minutes max request time |
| **Min Instances** | `0` | Scales to zero (cost-saving) |
| **Max Instances** | `10` | Auto-scales up to 10 |
| **Authentication** | `allow-unauthenticated` | Public access |

## 🚀 How to Deploy

```bash
cd /Users/ivan/Documents/Research/CyberBOT/backend
./deploy_backend.sh
```

**That's it!** The script will:
1. ✅ Build Docker image with all your code
2. ✅ Upload to Google Container Registry
3. ✅ Deploy to Cloud Run
4. ✅ Display your backend URL

**Expected time:** 5-10 minutes (first deployment)

## 📦 What's Included in Deployment

✅ FastAPI application (`api.py`)  
✅ Authentication system (`auth.py`)  
✅ Database models (`models.py`, `db.py`)  
✅ FAISS vector search (`answer_retriever.py`)  
✅ LLM integration (`llm_infer.py`)  
✅ Ontology validation (`ontology_validator.py`)  
✅ Follow-up detection (`followup_detector.py`)  
✅ API routes (`routes.py`)  
✅ SQLite database (`data.db`)  
✅ FAISS index files (`qa_faiss.index`, `qa_embeddings.npy`, `qa_metadata.json`)

## 🔗 After Deployment

### 1. Get Your Backend URL

The script will display something like:
```
Backend URL: https://cyberbot-backend-XXXXX-uc.a.run.app
```

### 2. Test the API

```bash
# Open API documentation
open https://cyberbot-backend-XXXXX-uc.a.run.app/docs

# Test health
curl https://cyberbot-backend-XXXXX-uc.a.run.app/docs
```

### 3. Update Frontend

Update your frontend deployment script with the new backend URL:

```bash
cd ../frontend

# Edit deploy_frontend.sh
# Change: CYBERBOT_BACKEND_URL="<your-new-backend-url>"

# Redeploy frontend
./deploy_frontend.sh
```

## ⚠️ Important Notes

### 1. Database Persistence

**Current:** SQLite runs in container (ephemeral storage)
- ✅ Simple to deploy
- ⚠️ Data lost on container restart
- ⚠️ Not suitable for production with multiple instances

**For Production:** Consider Cloud SQL
```bash
# Create PostgreSQL instance
gcloud sql instances create cyberbot-db \
    --database-version=POSTGRES_14 \
    --tier=db-f1-micro \
    --region=us-central1
```

### 2. API Keys

Make sure Together AI API key is set:
- Check `config.py`
- Or set as Cloud Run environment variable:
  ```bash
  --set-env-vars TOGETHER_API_KEY=your-key
  ```

### 3. CORS Configuration

Already configured in `api.py`:
```python
allow_origins=["*"]  # Update for production security
```

## 💰 Cost Estimate

With 2Gi memory, 2 CPUs, and min-instances=0:

| Traffic Level | Estimated Cost/Month |
|--------------|---------------------|
| Low (development) | $10-20 |
| Medium (testing) | $30-60 |
| High (production) | $100-200 |

**Free tier**: First 2M requests/month are free!

## 🔄 Update Workflow

When you make code changes:

```bash
cd backend
./deploy_backend.sh
```

No downtime! Cloud Run automatically:
- Builds new version
- Runs health checks
- Switches traffic to new version
- Keeps old version as backup

## 📊 Monitoring

### Logs
```bash
# Real-time
gcloud run services logs tail cyberbot-backend --region us-central1

# Recent logs
gcloud run services logs read cyberbot-backend --region us-central1 --limit 100
```

### Metrics
https://console.cloud.google.com/run/detail/us-central1/cyberbot-backend/metrics?project=cyberagents-prod

## 🐛 Common Issues

### "Memory limit exceeded"
**Solution**: Increase memory in `deploy_backend.sh`:
```bash
--memory 4Gi \
```

### "Model files not found"
**Solution**: Ensure FAISS index files are not in `.dockerignore`

### "Database locked"
**Solution**: SQLite doesn't handle concurrent writes well. Consider Cloud SQL for production.

### "Import errors"
**Solution**: Check all dependencies are in `requirements.txt`

## ✅ Deployment Checklist

Before deploying:
- [ ] `requirements.txt` has all dependencies
- [ ] `data.db` database is initialized
- [ ] FAISS index files exist (`qa_faiss.index`, etc.)
- [ ] Together AI API key is configured
- [ ] In backend directory
- [ ] gcloud CLI authenticated

After deploying:
- [ ] Note the backend URL
- [ ] Test `/docs` endpoint
- [ ] Test login endpoint
- [ ] Test query endpoint  
- [ ] Update frontend configuration
- [ ] Redeploy frontend
- [ ] Test full frontend-backend integration

## 🎉 Ready to Deploy!

```bash
cd /Users/ivan/Documents/Research/CyberBOT/backend
./deploy_backend.sh
```

Your CyberBOT backend will be live in ~5-10 minutes! 🚀

---

**Questions?** Check `BACKEND_DEPLOYMENT.md` for detailed documentation.
