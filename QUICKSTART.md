# Flask API Quick Start Guide

## Human notes
```bash
uv venv -p 3.10
source .venv/bin/activate
uv pip install -r requirements.txt
cd src
python3 -m render --replay <replay_path>
export API_KEY=el-junel
python3 -m app
gunicorn --bind 0.0.0.0:5000 --workers 4 --timeout 300 --access-logfile "-" --error-logfile "-" app:app
cd ..
docker build -t minimap_renderer_api:latest .
docker run --rm -e API_KEY=el-junel minimap_renderer_api:latest
```

## What Was Created

The following files and directories were added to implement the Flask API:

### New Files
- **`src/app.py`** - Main Flask application with all endpoints
- **`API.md`** - Detailed API documentation
- **`Dockerfile`** - Docker container configuration
- **`docker-compose.yml`** - Docker Compose setup
- **`.dockerignore`** - Files to exclude from Docker build
- **`.env.example`** - Example environment variables
- **`FLASK_API_IMPLEMENTATION_PLAN.md`** - Complete implementation plan

### New Directories
- **`uploads/`** - Storage for uploaded replay files
- **`outputs/`** - Storage for generated videos and JSON files

### Modified Files
- **`requirements.txt`** - Added Flask, gunicorn, werkzeug, python-dotenv
- **`README.md`** - Updated with Flask API documentation
- **`.gitignore`** - Added uploads/ and outputs/ directories

## How to Run

### Option 1: Direct Python (Development)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set API key:
```bash
export API_KEY="your-secret-api-key-here"
```

3. Run the server:
```bash
python -m src.app
```

The server will start at `http://localhost:5000`

### Option 2: Gunicorn (Production)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set API key:
```bash
export API_KEY="your-secret-api-key-here"
```

3. Run with gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 --timeout 300 src.app:app
```

### Option 3: Docker (Recommended)

1. Create `.env` file:
```bash
cp .env.example .env
# Edit .env and set your API_KEY
```

2. Build and run with Docker Compose:
```bash
docker-compose up -d
```

Or build manually:
```bash
docker build -t minimap-renderer-api .
docker run -d \
  -p 5000:5000 \
  -e API_KEY="your-secret-api-key-here" \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/outputs:/app/outputs \
  minimap-renderer-api
```

## Testing the API

### 1. Health Check (No Auth Required)
```bash
curl http://localhost:5000/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "minimap-renderer-api",
  "version": "1.0.0"
}
```

### 2. Test Authentication
```bash
# This should fail with 401
curl http://localhost:5000/api/render

# This should also fail with 401 (wrong key)
curl -H "X-API-Key: wrong-key" http://localhost:5000/api/render
```

### 3. Upload a Replay
```bash
curl -X POST \
  -H "X-API-Key: your-secret-api-key-here" \
  -F "file=@replays/1110.wowsreplay" \
  http://localhost:5000/api/render
```

Expected response:
```json
{
  "status": "success",
  "message": "Replay processed successfully",
  "video_url": "/outputs/1110_abc12345.mp4",
  "builds_url": "/outputs/1110_abc12345-builds.json",
  "replay_url": "/uploads/1110_abc12345.wowsreplay",
  "metadata": {
    "filename": "1110.wowsreplay",
    "client_version": "0.x.x.x",
    "unique_id": "abc12345"
  }
}
```

### 4. Download the Video
```bash
curl -H "X-API-Key: your-secret-api-key-here" \
  -O http://localhost:5000/outputs/1110_abc12345.mp4
```

## Important Notes

### Authentication
- All endpoints except `/health` require the `X-API-Key` header
- The API key is set via the `API_KEY` environment variable
- Generate a secure key: `python -c "import secrets; print(secrets.token_urlsafe(32))"`

### File Uploads
- Only `.wowsreplay` files are accepted
- Maximum file size: 100MB (configurable via `MAX_CONTENT_LENGTH`)
- Files are saved with unique IDs to prevent collisions

### Processing
- The API uses the same rendering logic as `src/render.py`
- Processing happens synchronously (may take several minutes for large replays)
- Progress bars are disabled for API calls (`use_tqdm=False`)

### Existing CLI Still Works
- The original `python -m render --replay <path>` command still works
- No changes were made to `src/render.py` or any renderer modules
- The Flask API simply imports and reuses the existing code

## Environment Variables

Create a `.env` file or export these variables:

```bash
# Required
API_KEY=your-secret-api-key-here

# Optional
FLASK_ENV=production
PORT=5000
MAX_CONTENT_LENGTH=104857600
UPLOAD_FOLDER=uploads
OUTPUT_FOLDER=outputs
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'werkzeug'"
Install dependencies: `pip install -r requirements.txt`

### "API_KEY environment variable must be set"
Set the API key: `export API_KEY="your-key-here"`

### "File too large"
Increase `MAX_CONTENT_LENGTH` environment variable (in bytes)

### Video generation fails
Check the logs for detailed error messages. Common issues:
- Invalid or corrupted replay file
- Missing game data or resources
- Unsupported replay version

## File Structure

```
minimap_renderer_api/
├── src/
│   ├── app.py                # Flask application
│   └── render.py             # Original CLI (unchanged)
├── uploads/                   # Uploaded replays
├── outputs/                   # Generated videos
├── Dockerfile                 # Docker configuration
├── docker-compose.yml         # Docker Compose setup
├── API.md                     # API documentation
├── README.md                  # Updated main README
└── requirements.txt           # Dependencies (updated)
```

## Next Steps

1. Generate a secure API key
2. Set up your environment variables
3. Test the health endpoint
4. Upload a test replay
5. Configure reverse proxy (nginx) for production
6. Set up HTTPS with SSL/TLS
7. Consider implementing rate limiting

For detailed API documentation, see [API.md](API.md).
