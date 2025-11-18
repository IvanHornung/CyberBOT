# CyberBOT Backend Deployment Guide

## 🎯 Backend Overview

This is the **CyberBOT Backend** - the FastAPI service that handles:
- User authentication (login/signup)
- Chat interface and Q&A
- RAG (Retrieval-Augmented Generation) with FAISS
- Ontology validation
- Question augmentation for follow-ups

## 🚀 Deploy to Google Cloud Run

### Quick Deployment

```bash
cd backend
./deploy_backend.sh
```

That's it! The script handles everything automatically.

## 📦 What Gets Deployed

- **FastAPI application** with all endpoints
- **FAISS index** for semantic search
- **SQLite database** (data.db)
- **Sentence transformer models**
- **Together AI integration** for LLM inference

## 🔧 Configuration

### Environment Variables

The backend currently uses:
- `PORT`: Set by Cloud Run (defaults to 8080)
- Together AI API key: Set in `config.py` or as environment variable

### Resource Allocation

Current Cloud Run settings:
- **Memory**: 2Gi (needed for ML models)
- **CPU**: 2 vCPUs
- **Timeout**: 300 seconds (5 minutes)
- **Scaling**: 0-10 instances

## 📝 Files Created

```
backend/
├── Dockerfile              # Container definition
├── requirements.txt        # Python dependencies
├── deploy_backend.sh       # Deployment script
├── .dockerignore          # Files to exclude from Docker
├── .gcloudignore          # Files to exclude from Cloud Build
└── BACKEND_DEPLOYMENT.md  # This file
```

## 🧪 Testing

### Test Locally

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run locally
uvicorn api:app --reload --port 8000

# Open http://localhost:8000/docs for API documentation
```

### Test with Docker

```bash
cd backend

# Build image
docker build -t cyberbot-backend .

# Run container
docker run -p 8080:8080 cyberbot-backend

# Open http://localhost:8080/docs
```

## 🔗 API Endpoints

After deployment, your API will have:

- `POST /register` - User registration
- `POST /login` - User login  
- `POST /query` - RAG-based Q&A
- `POST /questions/` - Store Q&A pairs
- `GET /questions/{user_id}` - Get user's Q&A history
- `GET /docs` - Interactive API documentation

## 📊 Monitoring

### View Logs
```bash
gcloud run services logs tail cyberbot-backend --region us-central1
```

### View Metrics
Visit: https://console.cloud.google.com/run/detail/us-central1/cyberbot-backend/metrics?project=cyberagents-prod

## 🔄 Update Deployment

When you make code changes:

```bash
cd backend
./deploy_backend.sh
```

No downtime - Cloud Run uses blue/green deployment!

## ⚠️ Post-Deployment

After backend is deployed:

1. **Note the backend URL** from deployment output
2. **Update frontend configuration**:
   ```bash
   cd ../frontend
   # Update .env.production:
   # BACKEND_URL=<your-backend-url>
   ```
3. **Redeploy frontend**:
   ```bash
   ./deploy_frontend.sh
   ```

## 🗄️ Database Considerations

### Current Setup: SQLite in Container

- ✅ Simple deployment
- ⚠️ Data persists only within container lifetime
- ⚠️ Data is lost when container restarts or scales

### For Production (Recommended)

Consider migrating to Cloud SQL or another persistent database:

```bash
# Create Cloud SQL instance
gcloud sql instances create cyberbot-db \
    --database-version=POSTGRES_14 \
    --tier=db-f1-micro \
    --region=us-central1

# Update connection in db.py to use Cloud SQL
```

## 💰 Cost Estimation

With current configuration:
- **Free tier**: 2 million requests/month
- **CPU**: ~$0.024/vCPU-hour
- **Memory**: ~$0.0025/GiB-hour  
- **Estimated**: $20-50/month for moderate traffic

## 🔐 Security Notes

Current setup:
- ✅ HTTPS enabled automatically
- ✅ Password hashing with bcrypt
- ✅ Public API (no Cloud IAM)
- ⚠️ Consider adding API keys for production
- ⚠️ Together AI key should be in environment variable

## 🐛 Troubleshooting

### Build fails with memory error
Increase memory in `deploy_backend.sh`:
```bash
--memory 4Gi \
```

### Import errors
Check `requirements.txt` has all dependencies

### FAISS index not found
Ensure `qa_faiss.index` is included in deployment (check .dockerignore)

### Database connection fails
Check `data.db` exists or initialize it:
```bash
python main.py
```

## 📚 Additional Resources

- **Cloud Run Docs**: https://cloud.google.com/run/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com
- **FAISS Documentation**: https://github.com/facebookresearch/faiss

---

**Ready to deploy?** Run: `./deploy_backend.sh`
