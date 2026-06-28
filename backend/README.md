# Log File Analyzer API

A Flask-based backend application for extracting errors and warnings from log files with AI-powered analysis.

## Features

- Accept `.txt` and `.log` file uploads (max 10MB)
- Case-insensitive pattern matching
- Extract ERROR, WARNING, FAIL, CRITICAL, and EXCEPTION entries
- **AI-powered analysis** using OpenAI GPT-4o-mini for:
  - Concise issue summary
  - Root cause identification
  - Actionable fix recommendations
- Return structured JSON with line numbers and content
- Automatic file cleanup after processing
- Comprehensive error handling
- Cost-efficient: AI analysis only when errors/warnings detected

## API Endpoints

### GET `/api/`
Health check endpoint.

**Response:**
```json
{
  "message": "Log File Analyzer API with AI Analysis",
  "version": "2.0",
  "endpoints": {
    "/api/upload": "POST - Upload log file for analysis with AI insights"
  }
}
```

### POST `/api/upload`
Upload and analyze a log file with AI-powered insights.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: Form data with `file` field containing the log file

**Supported file types:** `.txt`, `.log`
**Max file size:** 10MB

**Response (Success with AI Analysis):**
```json
{
  "success": true,
  "filename": "application.log",
  "data": {
    "total_lines": 20,
    "error_count": 7,
    "warning_count": 4,
    "errors": [
      {
        "line_number": 4,
        "content": "2024-01-15 10:25:33 ERROR Failed to connect to external API",
        "type": "ERROR"
      }
    ],
    "warnings": [
      {
        "line_number": 3,
        "content": "2024-01-15 10:24:12 WARNING Low memory available",
        "type": "WARNING"
      }
    ]
  },
  "ai_analysis": {
    "summary": "Comprehensive AI-generated analysis with root causes and fixes",
    "analyzed_errors": 7,
    "analyzed_warnings": 4
  }
}
```

**Response (Success without AI - clean logs):**
```json
{
  "success": true,
  "filename": "clean.log",
  "data": {
    "total_lines": 5,
    "error_count": 0,
    "warning_count": 0,
    "errors": [],
    "warnings": []
  }
}
```

**Response (Error):**
```json
{
  "error": "Error message here"
}
```

## Error Patterns Detected

The API searches for the following keywords (case-insensitive):
- `ERROR` - General errors
- `WARNING` - Warnings
- `FAIL` - Failures
- `CRITICAL` - Critical issues
- `EXCEPTION` - Exception traces

## Usage Examples

### Using cURL

```bash
# Health check
curl http://localhost:8001/api/

# Upload log file
curl -X POST http://localhost:8001/api/upload \
  -F "file=@/path/to/your/logfile.log"
```

### Using Python requests

```python
import requests

url = "http://localhost:8001/api/upload"
files = {"file": open("application.log", "rb")}

response = requests.post(url, files=files)
print(response.json())
```

## Sample Log Files

Sample log files are available in `/app/sample_logs/`:
- `application.log` - Standard application logs with various error levels
- `mixed_case.log` - Demonstrates case-insensitive matching

## Running Locally

The application runs on port 8001 via supervisor and supports hot reload for development.

```bash
# Check backend status
sudo supervisorctl status backend

# View backend logs
tail -f /var/log/supervisor/backend.err.log

# Restart backend (if needed)
sudo supervisorctl restart backend
```

## Technical Stack

- **Framework:** Flask 3.1.3
- **AI Integration:** emergentintegrations 0.1.0 with OpenAI GPT-4o-mini
- **WSGI to ASGI Adapter:** asgiref
- **Server:** uvicorn (via supervisor)
- **CORS:** flask-cors
- **Python:** 3.11+

## Configuration

The application uses environment variables for configuration:

```bash
# .env file
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
CORS_ORIGINS="*"
EMERGENT_LLM_KEY=sk-emergent-xxxxx  # AI analysis key
```

**Note:** The `EMERGENT_LLM_KEY` is a universal key that works with OpenAI, Claude, and Gemini models.

## Error Handling

- **400 Bad Request:** No file provided or invalid file type
- **413 Payload Too Large:** File exceeds 10MB limit
- **500 Internal Server Error:** Processing error (check logs)

## Security Notes

- Filenames are sanitized using `secure_filename()`
- Files are temporarily stored and immediately deleted after processing
- Only `.txt` and `.log` extensions are accepted
- File size limited to 10MB

## Project Structure

```
/app/backend/
├── server.py           # Main Flask application
├── requirements.txt    # Python dependencies
└── .env               # Environment variables

/app/sample_logs/       # Sample test files
├── application.log
└── mixed_case.log
```
