# Testing Guide

## Manual Testing Checklist

### PDF Upload
- [ ] Upload a simple PDF (< 5MB)
- [ ] Upload a larger PDF (10-50MB)
- [ ] Upload a scanned PDF (requires OCR)
- [ ] Try uploading non-PDF file (should fail)
- [ ] Try uploading PDF > 50MB (should fail)
- [ ] Verify chunks are created correctly
- [ ] Document appears in list

### Chat Interface
- [ ] Ask question about uploaded PDF
- [ ] Verify answer uses only PDF content
- [ ] Check sources are correctly cited
- [ ] Verify page numbers are accurate
- [ ] Test multiple questions
- [ ] Test chat history context
- [ ] Test clearing chat
- [ ] Disable upload → chat disabled

### Document Management
- [ ] View uploaded documents list
- [ ] See correct chunk counts
- [ ] Delete document from list
- [ ] Document no longer searchable after deletion
- [ ] Upload new document after deletion
- [ ] Upload multiple documents
- [ ] Switch between documents in questions

### Error Handling
- [ ] Empty question → no API call
- [ ] Invalid API key → error message
- [ ] Network timeout → error message
- [ ] File upload fails → error message
- [ ] API rate limit → graceful error
- [ ] Very large PDF → reasonable timeout

### UI/UX
- [ ] Responsive on mobile
- [ ] Responsive on tablet
- [ ] Responsive on desktop
- [ ] Loading indicators show
- [ ] Error messages clear
- [ ] Chat scrolls automatically
- [ ] Buttons are clickable
- [ ] Icons load correctly

### Performance
- [ ] PDF upload < 10 seconds (50MB)
- [ ] Chat response < 5 seconds
- [ ] No memory leaks on long usage
- [ ] No lag when scrolling
- [ ] Multiple uploads work fine
- [ ] No duplicate chunks

---

## API Testing

### Using cURL

#### Health Check
```bash
curl http://localhost:8000/health
# Expected: {"status": "healthy", ...}
```

#### Upload PDF
```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@test.pdf"
# Expected: {"success": true, "document_id": "...", ...}
```

#### Chat Query
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is this document about?",
    "chat_history": [],
    "top_k": 5
  }'
# Expected: {"answer": "...", "sources": [...], ...}
```

#### List Documents
```bash
curl http://localhost:8000/documents
# Expected: {"documents": [...], "count": N}
```

#### Delete Document
```bash
curl -X DELETE http://localhost:8000/documents/{doc_id}
# Expected: {"message": "Document deleted successfully"}
```

---

### Using Python

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# Health check
response = requests.get(f"{BASE_URL}/health")
print(response.json())

# Upload PDF
with open("test.pdf", "rb") as f:
    files = {"file": f}
    response = requests.post(f"{BASE_URL}/upload", files=files)
    doc_id = response.json()["document_id"]
    print(f"Uploaded: {doc_id}")

# Chat
payload = {
    "question": "What is the main topic?",
    "chat_history": [],
    "top_k": 5
}
response = requests.post(f"{BASE_URL}/chat", json=payload)
print(json.dumps(response.json(), indent=2))

# List
response = requests.get(f"{BASE_URL}/documents")
print(f"Documents: {response.json()['count']}")

# Delete
response = requests.delete(f"{BASE_URL}/documents/{doc_id}")
print(response.json())
```

---

## Unit Testing (Backend)

```bash
cd backend

# Create tests directory
mkdir tests

# Create test file
touch tests/test_pdf_processor.py
```

### Example Test
```python
import pytest
from utils.pdf_processor import PDFProcessor
from config import Settings

def test_pdf_processing():
    settings = Settings()
    processor = PDFProcessor(settings)
    
    # Test with sample PDF
    chunks = processor.process_pdf("test.pdf")
    
    assert len(chunks) > 0
    assert all("content" in chunk for chunk in chunks)
    assert all("metadata" in chunk for chunk in chunks)

def test_invalid_pdf():
    settings = Settings()
    processor = PDFProcessor(settings)
    
    chunks = processor.process_pdf("invalid.pdf")
    assert chunks == []

# Run tests
# pytest tests/test_pdf_processor.py -v
```

---

## Frontend Testing

```bash
cd frontend

# Run tests
npm test

# Run with coverage
npm test -- --coverage

# Run specific test
npm test -- ChatInterface
```

### Example React Test
```javascript
import { render, screen, fireEvent } from '@testing-library/react';
import ChatInterface from '../ChatInterface';

test('renders chat welcome message', () => {
  render(<ChatInterface documentsCount={0} />);
  expect(screen.getByText(/Welcome to DocuMind AI/i)).toBeInTheDocument();
});

test('disables input when no documents', () => {
  render(<ChatInterface documentsCount={0} />);
  const input = screen.getByPlaceholderText(/Upload a PDF first/i);
  expect(input).toBeDisabled();
});

test('enables input when documents uploaded', () => {
  render(<ChatInterface documentsCount={1} />);
  const input = screen.getByPlaceholderText(/Ask a question/i);
  expect(input).not.toBeDisabled();
});
```

---

## Integration Testing

### Test Scenario 1: Complete Workflow
1. Upload PDF → Verify success
2. Ask question → Verify answer
3. Verify sources → Check page numbers
4. Ask follow-up → Verify context
5. Delete document → Verify removal

### Test Scenario 2: Multiple Documents
1. Upload Document A
2. Upload Document B
3. Ask question → Should search both
4. Delete Document A
5. Ask question → Should search only Document B

### Test Scenario 3: Edge Cases
1. Empty PDF → Should handle gracefully
2. PDF without text → Should use OCR
3. Corrupted PDF → Should show error
4. Very long question → Should handle
5. Special characters → Should handle

---

## Performance Testing

### Load Testing
```python
import time
import requests
from concurrent.futures import ThreadPoolExecutor

BASE_URL = "http://localhost:8000"

def make_request():
    payload = {
        "question": "What is this?",
        "chat_history": [],
        "top_k": 5
    }
    start = time.time()
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    return time.time() - start

# Test 10 concurrent requests
with ThreadPoolExecutor(max_workers=10) as executor:
    times = list(executor.map(lambda _: make_request(), range(10)))
    print(f"Average: {sum(times)/len(times):.2f}s")
    print(f"Max: {max(times):.2f}s")
    print(f"Min: {min(times):.2f}s")
```

---

## Monitoring

### Backend Logs
```bash
# Monitor logs in real-time
tail -f backend/app.log

# Search for errors
grep ERROR backend/app.log

# Count requests
grep POST backend/app.log | wc -l
```

### Frontend Network Monitoring
1. Open DevTools (F12)
2. Go to Network tab
3. Filter by "fetch/XHR"
4. Check response times
5. Verify response payloads

### Memory Usage
```bash
# Monitor Python memory
pip install memory_profiler
python -m memory_profiler backend/main.py

# Monitor Node memory
node --max-old-space-size=4096 frontend/app.js
```

---

## Browser Compatibility

Test on:
- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)
- [ ] Mobile Chrome
- [ ] Mobile Safari

---

## Accessibility Testing

- [ ] Keyboard navigation works
- [ ] Screen reader compatible
- [ ] Color contrast sufficient
- [ ] Text size adjustable
- [ ] Error messages clear

---

## Security Testing

- [ ] File size validation works
- [ ] File type validation works
- [ ] No API key in frontend
- [ ] CORS configured correctly
- [ ] Input sanitization works
- [ ] No XSS vulnerabilities
- [ ] No SQL injection risks

---

## CI/CD Testing

Tests are automatically run on:
- `git push` to main/develop
- GitHub Actions in `.github/workflows/`
- Docker image build

---

## Test Results Template

```markdown
# Test Results - [Date]

## Manual Testing
- PDF Upload: ✅ PASS
- Chat Interface: ✅ PASS
- Document Management: ✅ PASS
- Error Handling: ✅ PASS
- Responsive Design: ✅ PASS

## API Testing
- Health Check: ✅ PASS
- Upload: ✅ PASS
- Chat: ✅ PASS
- List Documents: ✅ PASS
- Delete: ✅ PASS

## Performance
- Upload Time: 5.2s (< 10s) ✅
- Chat Response: 3.1s (< 5s) ✅
- Memory Usage: 245MB (normal) ✅

## Issues Found
None

## Test Coverage
- Backend: 85%
- Frontend: 78%

## Notes
All tests passed. Ready for deployment.
```

---

## Continuous Testing

Set up automated tests:

```bash
# Watch mode (re-run on file change)
cd backend
pytest --watch

# Frontend
cd frontend
npm test -- --watch
```

---

For detailed testing documentation, refer to your testing framework:
- Backend: [pytest docs](https://docs.pytest.org/)
- Frontend: [React Testing Library](https://testing-library.com/react)

---

Last Updated: January 2024
