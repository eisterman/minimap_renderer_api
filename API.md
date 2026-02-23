# Minimap Renderer API Documentation

## Overview

The Minimap Renderer API provides HTTP endpoints for uploading World of Warships replay files and generating minimap timelapse videos. The API is built with Flask and requires authentication for all endpoints except the health check.

## Base URL

```
http://localhost:5000
```

## Authentication

All endpoints (except `/health`) require authentication via a custom header:

```
X-API-Key: your-secret-api-key-here
```

The API key must match the value set in the `API_KEY` environment variable. If the key is missing or invalid, the API will return a `401 Unauthorized` response.

## Endpoints

### Health Check

Check if the API service is running.

**Endpoint:** `GET /health`

**Authentication:** Not required

**Response:**
```json
{
  "status": "healthy",
  "service": "minimap-renderer-api",
  "version": "1.0.0"
}
```

**Example:**
```bash
curl http://localhost:5000/health
```

---

### Upload and Process Replay

Upload a replay file and generate a minimap video.

**Endpoint:** `POST /api/render`

**Authentication:** Required

**Headers:**
- `X-API-Key`: Your API key
- `Content-Type`: multipart/form-data

**Body Parameters:**
- `file`: The replay file (.wowsreplay)

**Response (Success - 200):**
```json
{
  "status": "success",
  "message": "Replay processed successfully",
  "video_url": "/outputs/replay_abc123.mp4",
  "builds_url": "/outputs/replay_abc123-builds.json",
  "replay_url": "/uploads/replay_abc123.wowsreplay",
  "metadata": {
    "filename": "replay.wowsreplay",
    "client_version": "0.11.10.0",
    "unique_id": "abc123"
  }
}
```

**Response (Error - 400):**
```json
{
  "status": "error",
  "message": "No file part in request"
}
```

**Response (Error - 401):**
```json
{
  "status": "error",
  "message": "Missing X-API-Key header"
}
```

**Response (Error - 413):**
```json
{
  "status": "error",
  "message": "File too large. Maximum size is 100MB"
}
```

**Response (Error - 500):**
```json
{
  "status": "error",
  "message": "Error processing replay: <error details>"
}
```

**Example:**
```bash
curl -X POST \
  -H "X-API-Key: your-secret-api-key-here" \
  -F "file=@/path/to/replay.wowsreplay" \
  http://localhost:5000/api/render
```

---

### Download Generated Video

Download a generated video file.

**Endpoint:** `GET /outputs/<filename>`

**Authentication:** Required

**Headers:**
- `X-API-Key`: Your API key

**Parameters:**
- `filename`: The video filename from the render response

**Response:**
- The video file (MP4 format) as an attachment

**Example:**
```bash
curl -H "X-API-Key: your-secret-api-key-here" \
  -O http://localhost:5000/outputs/replay_abc123.mp4
```

---

### Download Builds JSON

Download the player builds JSON file.

**Endpoint:** `GET /outputs/<filename>`

**Authentication:** Required

**Headers:**
- `X-API-Key`: Your API key

**Parameters:**
- `filename`: The builds JSON filename from the render response

**Response:**
- The builds JSON file as an attachment

**Example:**
```bash
curl -H "X-API-Key: your-secret-api-key-here" \
  -O http://localhost:5000/outputs/replay_abc123-builds.json
```

---

### Download Uploaded Replay

Download the originally uploaded replay file.

**Endpoint:** `GET /uploads/<filename>`

**Authentication:** Required

**Headers:**
- `X-API-Key`: Your API key

**Parameters:**
- `filename`: The replay filename from the render response

**Response:**
- The replay file (.wowsreplay) as an attachment

**Example:**
```bash
curl -H "X-API-Key: your-secret-api-key-here" \
  -O http://localhost:5000/uploads/replay_abc123.wowsreplay
```

---

## Environment Variables

The API can be configured using the following environment variables:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `API_KEY` | **Yes** | - | Authentication key for API access |
| `FLASK_ENV` | No | `production` | Flask environment (development/production) |
| `PORT` | No | `5000` | Server port |
| `MAX_CONTENT_LENGTH` | No | `104857600` | Maximum file upload size in bytes (100MB) |
| `UPLOAD_FOLDER` | No | `uploads` | Directory for uploaded replay files |
| `OUTPUT_FOLDER` | No | `outputs` | Directory for generated videos |

## Running the API

### Development Mode

1. Set up environment variables:
```bash
export API_KEY="your-secret-api-key-here"
export FLASK_ENV="development"
```

2. Run the Flask server:
```bash
python -m src.app
```

The server will start on `http://0.0.0.0:5000` with debug mode enabled.

### Production Mode

For production, use gunicorn:

```bash
export API_KEY="your-secret-api-key-here"
gunicorn -w 4 -b 0.0.0.0:5000 src.app:app
```

This runs the API with 4 worker processes.

### Using Docker

See the main README.md for Docker deployment instructions.

## Error Codes

| Status Code | Description |
|-------------|-------------|
| `200` | Success |
| `400` | Bad Request (invalid file, missing parameters, etc.) |
| `401` | Unauthorized (missing or invalid API key) |
| `404` | Not Found (file doesn't exist) |
| `413` | Payload Too Large (file exceeds size limit) |
| `500` | Internal Server Error (processing failed) |

## Common Error Messages

### Authentication Errors

- `"Missing X-API-Key header"`: The request did not include the authentication header
- `"Invalid API key"`: The provided API key does not match the configured key

### File Upload Errors

- `"No file part in request"`: The request did not include a file
- `"No file selected"`: An empty file was submitted
- `"Invalid file type. Only .wowsreplay files are allowed"`: The file extension is not .wowsreplay
- `"File too large. Maximum size is 100MB"`: The uploaded file exceeds the size limit

### Processing Errors

- `"Invalid replay file: <details>"`: The replay file is corrupted or invalid
- `"Error processing replay: <details>"`: An error occurred during video generation

## Rate Limiting

Currently, there is no rate limiting implemented. For production use, consider:
- Implementing rate limiting per API key
- Using a reverse proxy (nginx) with rate limiting
- Implementing queue-based processing for concurrent requests

## Security Best Practices

1. **Use Strong API Keys**: Generate cryptographically secure random keys
   ```bash
   # Generate a secure API key
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **Use HTTPS**: Always deploy behind HTTPS in production
3. **Rotate Keys**: Periodically rotate API keys
4. **Monitor Access**: Log and monitor API access patterns
5. **Firewall**: Restrict access to trusted IP addresses if possible

## Example Workflow

Here's a complete example workflow using curl:

```bash
# 1. Set your API key
export API_KEY="your-secret-api-key-here"

# 2. Check if the API is healthy
curl http://localhost:5000/health

# 3. Upload and process a replay
RESPONSE=$(curl -s -X POST \
  -H "X-API-Key: $API_KEY" \
  -F "file=@replay.wowsreplay" \
  http://localhost:5000/api/render)

echo $RESPONSE

# 4. Extract the video URL from the response
VIDEO_URL=$(echo $RESPONSE | jq -r '.video_url')

# 5. Download the generated video
curl -H "X-API-Key: $API_KEY" \
  -O "http://localhost:5000$VIDEO_URL"

# 6. Download the builds JSON
BUILDS_URL=$(echo $RESPONSE | jq -r '.builds_url')
curl -H "X-API-Key: $API_KEY" \
  -O "http://localhost:5000$BUILDS_URL"
```

## Support

For issues and questions, please refer to the main project repository.
