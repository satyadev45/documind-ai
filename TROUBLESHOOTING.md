# Troubleshooting Guide

## Common Issues and Solutions

### Backend Issues

#### 1. OpenAI API Key Error
**Error**: `Invalid API key provided`

**Solution**:
1. Verify your API key in `backend/.env`
2. Check the key doesn't have trailing spaces
3. Ensure you have API credits remaining
4. Try regenerating the key from OpenAI dashboard

#### 2. ChromaDB Connection Failed
**Error**: `Failed to connect to ChromaDB`

**Solution**:
```bash
# Clear ChromaDB data
rm -rf backend/chroma_data

# Restart backend
python backend/main.py
```

#### 3. PDF Processing Error
**Error**: `Failed to extract text from PDF`

**Solution**:
- Check if file is a valid PDF
- Try a different PDF file
- Ensure Tesseract is installed for OCR:
  ```bash
  # Windows: Use Tesseract installer from GitHub
  # macOS:
  brew install tesseract
  # Linux:
  apt-get install tesseract-ocr
  ```

#### 4. Port Already in Use
**Error**: `Address already in use: 0.0.0.0:8000`

**Solution**:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

---

### Frontend Issues

#### 1. Cannot Connect to Backend
**Error**: `Failed to fetch from http://localhost:8000`

**Solution**:
1. Check if backend is running: `http://localhost:8000/health`
2. Verify `REACT_APP_API_URL` in `frontend/.env`
3. Check CORS configuration in `backend/config.py`

#### 2. Node Modules Issues
**Error**: `Cannot find module`

**Solution**:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm start
```

#### 3. Port 3000 Already in Use
**Error**: `Something is already running on port 3000`

**Solution**:
```bash
# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :3000
kill -9 <PID>
```

---

### Docker Issues

#### 1. Docker Daemon Not Running
**Error**: `Cannot connect to Docker daemon`

**Solution**:
- Start Docker Desktop (Windows/Mac)
- Start Docker service (Linux): `sudo systemctl start docker`

#### 2. Out of Disk Space
**Error**: `No space left on device`

**Solution**:
```bash
# Clean up Docker
docker system prune -a
docker volume prune
```

#### 3. Permission Denied
**Error**: `Got permission denied while trying to connect to Docker daemon`

**Solution**:
```bash
# macOS/Linux - add user to docker group
sudo usermod -aG docker $USER
# Log out and back in
```

---

### Deployment Issues

#### 1. Vercel Deployment Failed
**Error**: `Build failed`

**Solution**:
- Check build logs in Vercel dashboard
- Ensure `REACT_APP_API_URL` is set correctly
- Verify API is accessible from Vercel's IP range

#### 2. Render Deployment Failed
**Error**: `Build failed` or `Health check failed`

**Solution**:
- Check logs: `render logs <service-id>`
- Ensure `OPENAI_API_KEY` is set
- Verify port is 8000
- Check startup command is correct

#### 3. CORS Error in Production
**Error**: `Access to XMLHttpRequest blocked by CORS`

**Solution**:
Update `backend/config.py`:
```python
CORS_ORIGINS = [
    "https://your-frontend-domain.com",
    "http://localhost:3000"
]
```

---

### Performance Issues

#### 1. Slow Response Times
**Solution**:
- Check OpenAI API status
- Reduce `top_k` in chat requests (default: 5)
- Increase `chunk_overlap` for better context
- Optimize embeddings batch size

#### 2. High Memory Usage
**Solution**:
- Reduce `chunk_size` in `backend/config.py`
- Implement caching layer
- Use smaller embedding model (if applicable)
- Enable garbage collection tuning

#### 3. Many Timeouts
**Solution**:
```python
# Increase timeout in requests
response = requests.post(url, timeout=30)

# Or in axios (frontend)
axios.defaults.timeout = 30000;
```

---

### Data Issues

#### 1. Documents Not Retrievable
**Error**: `No results found for query`

**Solution**:
1. Check if documents are uploaded: `GET /documents`
2. Verify chunks were created (check `chunks_count`)
3. Try different search query
4. Check embedding model is loaded correctly

#### 2. Lost Vector Database
**Error**: `Collection not found`

**Solution**:
```bash
# ChromaDB data is in backend/chroma_data
# If lost, you need to re-upload PDFs
ls -la backend/chroma_data

# Backup ChromaDB before deleting
cp -r backend/chroma_data backend/chroma_data.backup
```

#### 3. Database Corruption
**Solution**:
```bash
# Clear and reinitialize
rm -rf backend/chroma_data
rm backend/test.db
# Restart backend
python backend/main.py
```

---

### API Issues

#### 1. 413 Payload Too Large
**Error**: `File size exceeds maximum`

**Solution**:
- File limit is 50MB by default
- Update `MAX_FILE_SIZE` in `backend/.env` if needed
- Split large files into smaller documents

#### 2. 500 Internal Server Error
**Error**: `Internal server error`

**Solution**:
1. Check backend logs for specific error
2. Verify all dependencies are installed
3. Check OpenAI API quotas
4. Verify PDF file is not corrupted

#### 3. Rate Limiting
**Error**: `Rate limit exceeded`

**Solution**:
- Reduce request frequency
- Implement exponential backoff
- Upgrade OpenAI plan for higher limits

---

### Development Issues

#### 1. Environment Variables Not Loaded
**Solution**:
- Ensure `.env` files are in correct directories
- Verify no spaces around `=` signs
- Reload environment after changes
- Check file encoding (should be UTF-8)

#### 2. Type Checking Errors (TypeScript)
**Solution**:
```bash
cd frontend
npx tsc --noEmit
```

#### 3. Python Import Errors
**Solution**:
```bash
# Verify virtual environment is activated
cd backend
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

---

### Testing Issues

#### 1. Backend Tests Failing
**Solution**:
```bash
cd backend
# Check specific test
pytest tests/test_pdf_processor.py -v

# Run with coverage
pytest --cov=.
```

#### 2. Frontend Tests Failing
**Solution**:
```bash
cd frontend
# Run tests in watch mode
npm test -- --watch

# Run specific test
npm test -- ChatInterface.test.tsx
```

---

### Browser Issues

#### 1. Blank Page
**Solution**:
1. Open browser console (F12)
2. Check for JavaScript errors
3. Clear browser cache
4. Try incognito/private window

#### 2. File Upload Not Working
**Solution**:
1. Check file size (max 50MB)
2. Verify file is PDF
3. Check browser permissions
4. Try different browser

#### 3. Chat Not Responding
**Solution**:
1. Check network tab (F12)
2. Verify backend is accessible
3. Check OpenAI API status
4. Try different question

---

## Getting Help

1. **Check existing GitHub issues**: https://github.com/username/documind-ai/issues
2. **Search StackOverflow** with error message
3. **Check official docs**:
   - FastAPI: https://fastapi.tiangolo.com
   - React: https://react.dev
   - OpenAI: https://platform.openai.com/docs
   - ChromaDB: https://docs.trychroma.com

4. **Open new issue** on GitHub with:
   - Clear error message
   - Steps to reproduce
   - Environment details (OS, versions)
   - Logs and screenshots

---

## Performance Tuning

### For Faster Responses
```python
# Reduce context size
chunk_size=500  # Instead of 1000

# Use fewer top results
top_k=3  # Instead of 5

# Use faster embedding model
embedding_model="sentence-transformers/all-MiniLM-L6-v2"  # Already optimized
```

### For Better Accuracy
```python
# Increase context size
chunk_size=1500

# Use more results
top_k=10

# Increase overlap
chunk_overlap=500
```

---

## Debugging Tips

### Backend Debugging
```python
# Add logging
import logging
logger = logging.getLogger(__name__)
logger.info(f"Query: {query}")
logger.debug(f"Retrieved chunks: {len(chunks)}")

# Use pdb
import pdb; pdb.set_trace()
```

### Frontend Debugging
```javascript
// Check API calls
console.log('API Response:', response);

// Check state
console.log('Chat history:', chatHistory);

// Use React DevTools browser extension
```

### Docker Debugging
```bash
# Check logs
docker logs container_name

# Execute command in container
docker exec -it container_name bash

# Inspect image
docker inspect image_name
```

---

## Reporting Bugs

Use this template when reporting bugs:

```markdown
## Description
Brief description of the issue

## Steps to Reproduce
1. ...
2. ...
3. ...

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- OS: Windows 10 / macOS 13 / Ubuntu 22.04
- Python: 3.11
- Node: 18
- Browser: Chrome 120

## Logs/Screenshots
[Paste relevant logs or screenshots]
```

---

Last Updated: January 2024
