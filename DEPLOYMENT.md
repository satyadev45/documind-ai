# Deployment Guide

## Deployment Options

This guide covers multiple deployment options for DocuMind AI.

## 1. Local Development

### Prerequisites
- Python 3.11+
- Node.js 18+
- Tesseract OCR
- OpenAI API Key

### Setup

```bash
# Clone repository
git clone <repository-url>
cd DocuMind AI

# Run setup script
chmod +x setup-dev.sh
./setup-dev.sh

# Update backend/.env with OpenAI API key
# Update frontend/.env if needed

# Start development servers
chmod +x start-dev.sh
./start-dev.sh
```

Access the application at: `http://localhost:3000`

---

## 2. Docker Deployment

### Build and Run with Docker

```bash
# Build images
docker-compose build

# Run services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop services
docker-compose down
```

### Environment Variables for Docker

Create a `.env` file in the root directory:

```bash
OPENAI_API_KEY=your_api_key_here
CHROMA_DB_PATH=/app/chroma_data
DATABASE_URL=sqlite:///./test.db
```

---

## 3. Cloud Deployment - Vercel (Frontend)

### Prerequisites
- Vercel account
- GitHub repository

### Steps

1. **Push to GitHub**
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/username/documind-ai.git
git push -u origin main
```

2. **Deploy Frontend to Vercel**
   - Go to https://vercel.com
   - Click "New Project"
   - Import GitHub repository
   - Select `frontend` directory
   - Add environment variable: `REACT_APP_API_URL=https://your-backend-url.com`
   - Deploy

3. **Configure Environment**
```bash
# In Vercel dashboard
- Environment Variables:
  REACT_APP_API_URL=https://your-backend-url.com
- Domains: Add your custom domain
```

### Vercel Configuration File (`vercel.json`)

```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "build",
  "env": {
    "REACT_APP_API_URL": "@react_app_api_url"
  }
}
```

---

## 4. Cloud Deployment - Render (Backend)

### Prerequisites
- Render account
- GitHub repository

### Steps

1. **Create Render Service**
   - Go to https://render.com
   - New → Web Service
   - Connect GitHub repository
   - Select `backend` directory

2. **Configure Service**
   - **Name**: `documind-ai-backend`
   - **Region**: Choose nearest region
   - **Branch**: `main`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port 8000`

3. **Environment Variables**
```
OPENAI_API_KEY=your_api_key
CHROMA_DB_PATH=/app/chroma_data
LLM_MODEL=gpt-3.5-turbo
LLM_TEMPERATURE=0.7
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

4. **Deploy**
   - Click "Deploy"
   - Wait for build to complete
   - Your backend will be available at: `https://documind-ai-backend.onrender.com`

### Render Configuration File (`render.yaml`)

```yaml
services:
  - type: web
    name: documind-ai-backend
    env: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port 8000
    envVars:
      - key: OPENAI_API_KEY
        scope: build
      - key: CHROMA_DB_PATH
        value: /app/chroma_data
```

---

## 5. AWS Deployment (ECS)

### Prerequisites
- AWS Account
- AWS CLI configured
- ECR repositories

### Steps

1. **Create ECR Repositories**
```bash
aws ecr create-repository --repository-name documind-ai-backend --region us-east-1
aws ecr create-repository --repository-name documind-ai-frontend --region us-east-1
```

2. **Build and Push Docker Images**
```bash
# Get login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build backend
docker build -t documind-ai-backend ./backend
docker tag documind-ai-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/documind-ai-backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/documind-ai-backend:latest

# Build frontend
docker build -t documind-ai-frontend ./frontend
docker tag documind-ai-frontend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/documind-ai-frontend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/documind-ai-frontend:latest
```

3. **Create ECS Cluster**
```bash
aws ecs create-cluster --cluster-name documind-ai
```

4. **Create Task Definitions**
   - Use CloudFormation or AWS Console
   - Reference ECR images
   - Configure environment variables
   - Set memory/CPU requirements

5. **Deploy Services**
```bash
aws ecs create-service \
  --cluster documind-ai \
  --service-name documind-backend \
  --task-definition documind-backend:1 \
  --desired-count 1
```

---

## 6. Google Cloud Deployment

### Steps

1. **Set up Google Cloud Project**
```bash
gcloud projects create documind-ai
gcloud config set project documind-ai
```

2. **Build and Push to Artifact Registry**
```bash
# Enable services
gcloud services enable artifactregistry.googleapis.com
gcloud services enable run.googleapis.com

# Build and push backend
gcloud builds submit backend --region=us-central1

# Build and push frontend
gcloud builds submit frontend --region=us-central1
```

3. **Deploy to Cloud Run**
```bash
# Deploy backend
gcloud run deploy documind-ai-backend \
  --image gcr.io/documind-ai/backend \
  --region us-central1 \
  --set-env-vars OPENAI_API_KEY=your_key

# Deploy frontend
gcloud run deploy documind-ai-frontend \
  --image gcr.io/documind-ai/frontend \
  --region us-central1 \
  --set-env-vars REACT_APP_API_URL=https://backend-url
```

---

## 7. Production Checklist

- [ ] Update OpenAI API key in environment variables
- [ ] Enable CORS for production domain
- [ ] Set up HTTPS/SSL certificates
- [ ] Configure database persistence
- [ ] Set up monitoring and logging
- [ ] Configure backup strategy for vector database
- [ ] Set rate limiting on API endpoints
- [ ] Add authentication (if needed)
- [ ] Set up CI/CD pipeline
- [ ] Configure CDN for frontend assets
- [ ] Add security headers
- [ ] Test all features in staging environment
- [ ] Set up health checks
- [ ] Configure auto-scaling

---

## 8. Monitoring and Logging

### Backend Logging
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

### Health Check Endpoint
```bash
curl https://your-backend.com/health
```

---

## 9. Troubleshooting Deployments

### Common Issues

**502 Bad Gateway**
- Check if backend service is running
- Verify environment variables
- Check logs: `docker-compose logs backend`

**Frontend can't connect to backend**
- Verify `REACT_APP_API_URL` environment variable
- Check CORS configuration
- Ensure backend is running and accessible

**ChromaDB persistence issues**
- Check volume mounts in Docker
- Verify directory permissions
- Check available disk space

**Out of memory**
- Increase container memory limits
- Reduce chunk overlap
- Implement pagination for large document lists

---

## 10. Database Backup

### ChromaDB Backup
```bash
# Backup vector database
docker exec documind-ai-backend cp -r /app/chroma_data ./backup/chroma_data_$(date +%Y%m%d)

# Restore from backup
docker exec documind-ai-backend cp -r ./backup/chroma_data_latest /app/chroma_data
```

---

## 11. Cost Optimization

- **Use spot instances** for non-critical workloads
- **Optimize OpenAI usage** - cache responses
- **Use efficient embeddings** model
- **Compress vector storage** - remove duplicates
- **Set resource quotas** in cloud platform
- **Monitor API costs** regularly

---

## 12. Performance Tuning

### Backend
- Increase chunk_size for faster queries (trade-off: less specific)
- Implement caching for frequent queries
- Use connection pooling for database
- Enable GZIP compression

### Frontend
- Lazy load components
- Implement virtual scrolling for long lists
- Cache API responses in localStorage
- Minify and bundle JavaScript

---

For detailed deployment support, refer to the specific cloud provider documentation.
