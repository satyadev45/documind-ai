# Installation & Setup Guide

Complete step-by-step guide to get DocuMind AI running.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Setup](#docker-setup)
4. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required
- **Python**: 3.11 or higher
- **Node.js**: 18 or higher (with npm)
- **Git**: Latest version
- **OpenAI API Key**: Get from https://platform.openai.com/api-keys

### Optional (for OCR support)
- **Tesseract**: Binary for PDF text extraction from scanned documents

### System Requirements
- **RAM**: Minimum 4GB, recommended 8GB+
- **Storage**: 2GB free space
- **OS**: Windows 10+, macOS 10.15+, Ubuntu 18.04+

---

## Local Development

### Step 1: Clone Repository
```bash
git clone https://github.com/YOUR_USERNAME/documind-ai.git
cd documind-ai
```

### Step 2: Backend Setup

#### Create Virtual Environment
```bash
# Windows
python -m venv backend/venv
backend\venv\Scripts\activate

# macOS/Linux
python3 -m venv backend/venv
source backend/venv/bin/activate
```

#### Install Dependencies
```bash
cd backend
pip install --upgrade pip
pip install -r requirements.txt
cd ..
```

#### Configure Environment
```bash
cd backend
cp .env.example .env
# Edit .env with your OpenAI API key
nano .env  # or use your preferred editor
```

**Required in .env:**
```
OPENAI_API_KEY=sk-xxxxx  # Your actual key
```

#### Install Tesseract (Optional, for OCR)
```bash
# Windows: Download installer from https://github.com/UB-Mannheim/tesseract/wiki
# Add to PATH and set in .env:
TESSERACT_PATH=/path/to/tesseract.exe

# macOS
brew install tesseract

# Ubuntu
sudo apt-get install tesseract-ocr
```

### Step 3: Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment
cp .env.example .env
# Edit if needed (default is usually fine)
```

### Step 4: Start Development Servers

#### Terminal 1 - Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python main.py
```
Backend will start on: `http://localhost:8000`

#### Terminal 2 - Frontend
```bash
cd frontend
npm start
```
Frontend will start on: `http://localhost:3000`

### Step 5: Verify Installation

Check all services are running:
- Backend Health: http://localhost:8000/health
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:3000

---

## Docker Setup

### Prerequisites
- **Docker**: 20.10+
- **Docker Compose**: 1.29+

### Installation

#### Windows/Mac
Download and install [Docker Desktop](https://www.docker.com/products/docker-desktop)

#### Linux
```bash
sudo apt-get update
sudo apt-get install docker.io docker-compose
sudo usermod -aG docker $USER
# Log out and back in
```

### Build and Run

```bash
# Navigate to project root
cd documind-ai

# Build images
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop services
docker-compose down
```

Services will be available at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Rebuild After Changes
```bash
# Rebuild specific service
docker-compose build backend

# Restart service
docker-compose restart backend
```

### Persist Data
Data is automatically persisted in Docker volumes:
- `chroma_data/`: Vector database
- `uploads/`: Uploaded PDFs
- `test.db`: SQLite database

---

## Environment Setup

### Backend (.env)
```bash
# Required
OPENAI_API_KEY=sk-xxxxx

# Optional (defaults provided)
LLM_MODEL=gpt-3.5-turbo
LLM_TEMPERATURE=0.7
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
MAX_FILE_SIZE=52428800
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHROMA_DB_PATH=./chroma_data
DATABASE_URL=sqlite:///./test.db
```

### Frontend (.env)
```bash
REACT_APP_API_URL=http://localhost:8000
```

### For Production
```bash
# Backend
OPENAI_API_KEY=sk-xxxxx
LLM_MODEL=gpt-3.5-turbo
CORS_ORIGINS=["https://yourdomain.com","http://localhost:3000"]
SECRET_KEY=your-secure-random-key
ALGORITHM=HS256

# Frontend
REACT_APP_API_URL=https://api.yourdomain.com
```

---

## Verify Installation

### Quick Test
1. Open http://localhost:3000
2. You should see DocuMind AI interface
3. Click Documents tab
4. Try uploading a test PDF
5. Click Chat tab
6. Ask a question about the PDF

### Full Test
```bash
# Terminal - Test backend
curl http://localhost:8000/health

# Terminal - Test upload
curl -X POST http://localhost:8000/upload \
  -F "file=@test.pdf"

# Terminal - Test chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"What is this?","chat_history":[],"top_k":5}'
```

---

## Common Setup Issues

### Issue: Python Not Found
```bash
# Check Python version
python --version
# Or use python3
python3 --version
```

### Issue: Pip Modules Not Found
```bash
# Ensure venv is activated
source venv/bin/activate  # or venv\Scripts\activate

# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

### Issue: Node Modules Not Installing
```bash
cd frontend
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

### Issue: Port Already in Use
```bash
# Find process using port
lsof -i :8000  # or :3000

# Kill process
kill -9 <PID>
```

### Issue: OpenAI API Key Not Working
1. Verify key is correct in .env
2. Check no spaces around `=`
3. Ensure file is saved
4. Restart backend
5. Check API credits on OpenAI dashboard

---

## First Run Checklist

- [ ] Python 3.11+ installed
- [ ] Node.js 18+ installed
- [ ] OpenAI API key obtained
- [ ] Repository cloned
- [ ] Virtual environment created and activated
- [ ] Backend dependencies installed
- [ ] Backend .env configured with API key
- [ ] Frontend dependencies installed
- [ ] Backend started successfully
- [ ] Frontend started successfully
- [ ] Can access http://localhost:3000
- [ ] Can upload a PDF
- [ ] Can ask questions about PDF
- [ ] Receive answers with sources

---

## Next Steps

1. **Read**: [QUICKSTART.md](QUICKSTART.md) for 5-minute setup
2. **Learn**: [README.md](README.md) for architecture details
3. **Deploy**: [DEPLOYMENT.md](DEPLOYMENT.md) for production setup
4. **Test**: [TESTING.md](TESTING.md) for testing guide
5. **API**: [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for API reference

---

## Getting Help

1. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
2. Search GitHub issues
3. Check Docker logs: `docker-compose logs`
4. Open GitHub issue with:
   - Error message
   - Steps to reproduce
   - Environment details
   - Logs/screenshots

---

## Additional Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com
- **React Docs**: https://react.dev
- **ChromaDB Docs**: https://docs.trychroma.com
- **OpenAI API Docs**: https://platform.openai.com/docs
- **Sentence Transformers**: https://www.sbert.net

---

## Support

Need help?
- 📖 Documentation: See README.md
- 🐛 Bugs: Open GitHub issue
- 💬 Questions: GitHub discussions
- 📧 Email: [Your contact]

---

Last Updated: January 2024
