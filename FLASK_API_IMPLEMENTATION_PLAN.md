# Flask API Implementation Plan

## Overview
This document outlines the plan to create a Flask web server as a new entry point for the minimap renderer. The Flask API will provide an HTTP interface for uploading replay files and downloading generated videos, while keeping the existing `src/render.py` CLI tool intact.

## Architecture

```
Client -> [Auth Header Check] -> Flask API -> ReplayParser -> Renderer -> Video Output
                                      |                                         |
                                   uploads/                                 outputs/
```

## Authentication

All API endpoints (except `/health`) require authentication via a custom header:
- **Header Name:** `X-API-Key`
- **Header Value:** Must match the value set in the `API_KEY` environment variable
- **401 Response:** Returned if header is missing or invalid

The API key is loaded from the environment variable `API_KEY` at startup.

## Directory Structure

```
minimap_renderer_api/
├── Dockerfile                      # Docker container configuration
├── .env.example                    # Example environment variables
├── uploads/                        # Uploaded replay files storage
├── outputs/                        # Generated videos and JSON files
├── src/
│   ├── app.py                      # New Flask application entry point
│   └── render.py                   # Existing CLI tool (unchanged)
└── requirements.txt                # Updated with Flask dependencies
```

## API Endpoints

### 1. POST /api/render
**Purpose:** Upload and process a replay file

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Headers: `X-API-Key: <your-api-key>`
- Body: `file` parameter with replay file

**Response (Success):**
```json
{
  "status": "success",
  "message": "Replay processed successfully",
  "video_url": "/outputs/replay_12345.mp4",
  "builds_url": "/outputs/replay_12345-builds.json",
  "metadata": {
    "filename": "replay_12345.wowsreplay",
    "client_version": "0.11.x.x"
  }
}
```

**Response (Error):**
```json
{
  "status": "error",
  "message": "Invalid replay file format"
}
```

### 2. GET /uploads/<filename>
**Purpose:** Download uploaded replay files
**Headers:** `X-API-Key: <your-api-key>`
- Static file serving from uploads/ directory

### 3. GET /outputs/<filename>
**Purpose:** Download generated videos or builds JSON
**Headers:** `X-API-Key: <your-api-key>`
- Static file serving from outputs/ directory

### 4. GET /health
**Purpose:** Health check endpoint (No authentication required)
**Response:**
```json
{
  "status": "healthy",
  "service": "minimap-renderer-api"
}
```

## Task List

### Task 1: Analyze existing render.py processing logic
**Status:** Pending

Review `src/render.py` to understand:
- How ReplayParser is initialized (line 18-20)
- How Renderer is configured (line 23-28)
- Output file naming and location
- Error handling patterns
- Logging configuration

### Task 2: Create directory structure for Flask server
**Status:** Pending

Create:
- `uploads/` directory for replay files
- `outputs/` directory for generated videos
- Update `.gitignore` to exclude these directories

### Task 3: Create Flask application entry point
**Status:** Pending

Create `src/app.py` with:
- Flask app initialization
- Configuration variables (upload folder, max file size, allowed extensions)
- Environment variable loading (API_KEY)
- Basic app structure
- CORS configuration if needed

### Task 4: Implement replay file upload endpoint
**Status:** Pending

Implement POST `/api/render`:
- Accept file upload
- Validate file type (.wowsreplay)
- Generate unique filename to avoid collisions
- Save to uploads/ directory
- Return upload confirmation

### Task 5: Implement replay processing logic in Flask
**Status:** Pending

Add processing to upload endpoint:
- Open uploaded file in binary mode
- Call ReplayParser (replicate src/render.py:18-20)
- Initialize Renderer (replicate src/render.py:23-28)
- Save outputs to outputs/ directory
- Handle exceptions gracefully
- Return JSON with video URL

### Task 6: Implement static file serving endpoints
**Status:** Pending

Create:
- GET `/uploads/<filename>` endpoint
- GET `/outputs/<filename>` endpoint
- Use Flask's `send_from_directory()` for security
- Set appropriate Content-Type headers

### Task 7: Add Flask dependencies to requirements
**Status:** Pending

Add to requirements.txt:
- Flask>=2.3.0
- Flask-CORS (if needed)
- Werkzeug
- gunicorn (for production)

### Task 8: Implement error handling and logging
**Status:** Pending

Add:
- HTTP error handlers (400, 404, 500, 413)
- Validation error responses
- Processing error handling
- Integration with existing LOGGER from renderer.utils
- Request logging

### Task 9: Create API documentation
**Status:** Pending

Document:
- All endpoints with examples
- Request/response formats
- How to run the server
- Example curl commands
- Environment variables

### Task 10: Add basic health check endpoint
**Status:** Pending

Implement GET `/health`:
- Simple status check
- Returns 200 OK
- JSON response with service info

### Task 11: Implement authentication middleware
**Status:** Pending

Create authentication decorator/middleware:
- Read API_KEY from environment variable at startup
- Create decorator function to check X-API-Key header
- Apply decorator to all endpoints except /health
- Return 401 Unauthorized if key is missing or invalid
- Return proper JSON error response for auth failures

### Task 12: Test the Flask API end-to-end
**Status:** Pending

Test:
- Authentication with valid API key
- Authentication rejection with invalid/missing key
- File upload functionality
- Video generation
- Static file downloads
- Error cases
- Verify src/render.py still works independently

### Task 13: Create updated README documentation
**Status:** Pending

Update README.md with:
- New Flask API section describing the web server
- Installation instructions for API dependencies
- Environment variable configuration (API_KEY)
- How to run the Flask server
- API endpoint documentation with examples
- Docker deployment instructions
- Keep existing CLI documentation for src/render.py
- Add troubleshooting section

### Task 14: Create Dockerfile for containerization
**Status:** Pending

Create Dockerfile that:
- Uses appropriate Python base image (python:3.10-slim)
- Copies application code
- Installs dependencies from requirements.txt
- Creates uploads/ and outputs/ directories
- Exposes Flask port (5000)
- Sets up environment variables
- Runs the Flask app with gunicorn
- Includes .dockerignore file to exclude unnecessary files

## Key Requirements

1. **No modifications to existing code:** The implementation must not touch `src/render.py` or any other existing modules
2. **Reuse existing logic:** Import and use ReplayParser and Renderer classes as-is
3. **Authentication:** All endpoints (except /health) must require X-API-Key header matching API_KEY environment variable
4. **Proper error handling:** Handle all failure cases gracefully with appropriate HTTP status codes
5. **File management:** Use unique filenames to avoid collisions
6. **Security:** Validate file types and sizes, use safe file serving methods
7. **Logging:** Integrate with existing logging infrastructure
8. **Docker support:** Must be runnable in a Docker container

## Implementation Notes

- The Flask app will import from `replay_parser` and `renderer` modules just like `src/render.py` does
- File naming pattern: Use UUID or timestamp to ensure uniqueness
- Consider cleanup strategy for old files (manual or automated)
- For production, use gunicorn or uwsgi instead of Flask dev server
- API_KEY must be set as an environment variable before starting the server
- Create .env.example file showing required environment variables

## Example Usage

### Running Locally

```bash
# Set the API key
export API_KEY="your-secret-api-key-here"

# Start the Flask server
python -m src.app

# Upload and process a replay
curl -X POST \
  -H "X-API-Key: your-secret-api-key-here" \
  -F "file=@replay.wowsreplay" \
  http://localhost:5000/api/render

# Download the generated video
curl -H "X-API-Key: your-secret-api-key-here" \
  -O http://localhost:5000/outputs/replay_12345.mp4

# Health check (no auth required)
curl http://localhost:5000/health
```

### Running with Docker

```bash
# Build the Docker image
docker build -t minimap-renderer-api .

# Run the container
docker run -d \
  -p 5000:5000 \
  -e API_KEY="your-secret-api-key-here" \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/outputs:/app/outputs \
  minimap-renderer-api

# Upload and process a replay
curl -X POST \
  -H "X-API-Key: your-secret-api-key-here" \
  -F "file=@replay.wowsreplay" \
  http://localhost:5000/api/render
```

## Environment Variables

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| API_KEY | Yes | Authentication key for API access | `my-secret-key-123` |
| FLASK_ENV | No | Flask environment (development/production) | `production` |
| MAX_CONTENT_LENGTH | No | Maximum file upload size in bytes | `104857600` (100MB) |
| UPLOAD_FOLDER | No | Directory for uploaded files | `uploads` |
| OUTPUT_FOLDER | No | Directory for generated files | `outputs` |

## Future Enhancements (Optional)

- Async processing with Celery for long-running renders
- WebSocket for real-time progress updates
- Queue system for multiple concurrent requests
- Database for tracking processed replays
- Rate limiting per API key
- Automatic cleanup of old files
- Multiple API keys with different permissions
