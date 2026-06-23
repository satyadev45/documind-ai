# Quick Start

Get it running fast.

## What You Need
- Python 3.11+ 
- Node.js 18+
- OpenAI API key

## 1. Backend (2 min)
```bash
cd backend
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# Add your OPENAI_API_KEY to .env
```

## 2. Frontend (1 min)
```bash
cd ../frontend
npm install
cp .env.example .env
```

## 3. Start It

**Terminal 1:**
```bash
cd backend
source venv/Scripts/activate
python main.py
# Backend runs at http://localhost:8000
```

**Terminal 2:**
```bash
cd frontend
npm start
# Frontend at http://localhost:3000
```
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
# Runs on http://localhost:3000
```

## Step 5: Use the Application
1. Open http://localhost:3000
2. Click "Documents" tab
3. Upload a PDF (drag & drop or click)
4. Click "Chat" tab
5. Ask questions about your PDF!

---

## Docker Quick Start
```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Access at http://localhost:3000
```

---

## Verify Everything Works
- ✅ Backend: http://localhost:8000/health
- ✅ API Docs: http://localhost:8000/docs
- ✅ Frontend: http://localhost:3000
- ✅ Upload a PDF → Ask a question → See answer with sources

---

## Common Quick Fixes

| Issue | Fix |
|-------|-----|
| `Module not found` | Run `pip install -r requirements.txt` |
| `Port already in use` | Use different port: `python main.py --port 8001` |
| `API key error` | Check `.env` file has valid OpenAI key |
| `Can't connect to backend` | Ensure backend is running on 8000 |

---

## Next Steps
1. Explore the chat interface
2. Try uploading different PDF types
3. Check the API documentation at `/docs`
4. Deploy to production (see DEPLOYMENT.md)

---

**Questions?** Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
