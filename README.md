## Minimap Renderer Original Readme

![Tests](https://github.com/WoWs-Builder-Team/minimap_renderer/actions/workflows/tests.yml/badge.svg)

Minimap Renderer parses World of Warships replays to create a timelapse video that resembles the in-game minimap.

 ![enter image description here](images/minimap.gif)

Try it on in [Google Colab](https://colab.research.google.com/drive/1OyomQe5pHaDDozpt0rs9JMg54No8QMjE?usp=sharing)

### Installation

1. Install Python 3.10
2. Create a Python virtual environment and activate it.
	- Linux
		```
		python3.10 -m venv venv && . venv/bin/activate
		```
	- Windows
		```
		py -3.10 -m venv venv && venv\Scripts\activate.bat
		```
	- You should now see `(venv)` at the start of the command prompt.
3. Install the renderer package. To install the renderer package use this command.
	```
	pip install --upgrade --force-reinstall git+https://github.com/WoWs-Builder-Team/minimap_renderer.git
	```
4. You're all set.

### Usage

There are two ways to use the Minimap Renderer:

#### 1. Command Line Interface (CLI)

Replays can be rendered with `render` module. The full usage is:
```bash
python -m render --replay <replay_path>
```
This will create a `.mp4` file from your replay file.

Since the renderer is installed to a virtual environment, you need to activate it once before you render. Once activated, you can render any replay file as long as it is a valid replay file.

#### 2. Flask Web API

The Minimap Renderer also provides a Flask-based web API for uploading replays and downloading generated videos via HTTP endpoints.

**Quick Start:**

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and set your API key
export API_KEY="your-secret-api-key-here"
```

3. Run the Flask server:
```bash
# Development mode
python -m src.app

# Production mode with gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 src.app:app
```

4. Upload a replay via API:
```bash
curl -X POST \
  -H "X-API-Key: your-secret-api-key-here" \
  -F "file=@replay.wowsreplay" \
  http://localhost:5000/api/render
```

**API Endpoints:**

- `GET /health` - Health check (no authentication required)
- `POST /api/render` - Upload and process a replay file
- `GET /uploads/<filename>` - Download uploaded replay files
- `GET /outputs/<filename>` - Download generated videos or builds JSON

For detailed API documentation, see [API.md](API.md).

**Docker Deployment:**

The easiest way to run the API is using Docker:

```bash
# Build the Docker image
docker build -t minimap-renderer-api .

# Run the container
docker run -d \
  -p 5000:5000 \
  -e API_KEY="your-secret-api-key-here" \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/outputs:/app/outputs \
  --name minimap-renderer \
  minimap-renderer-api
```

**Environment Variables:**

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `API_KEY` | **Yes** | - | Authentication key for API access |
| `FLASK_ENV` | No | `production` | Flask environment (development/production) |
| `PORT` | No | `5000` | Server port |
| `MAX_CONTENT_LENGTH` | No | `104857600` | Max file upload size in bytes (100MB) |
| `UPLOAD_FOLDER` | No | `uploads` | Directory for uploaded replay files |
| `OUTPUT_FOLDER` | No | `outputs` | Directory for generated videos |

**Security Notes:**

- All API endpoints (except `/health`) require authentication via `X-API-Key` header
- Generate a secure API key using: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
- Always use HTTPS in production
- Consider implementing rate limiting for production deployments

### License

This project is licensed under the GNU AGPLv3 License.

### Credits and Links

<img src="https://resources.jetbrains.com/storage/products/company/brand/logos/jb_beam.png" alt="JetBrains Logo (Main) logo." height="200">

- This project is supported by [Jetbrains](https://www.jetbrains.com/) through their [Open Source Support](https://jb.gg/OpenSourceSupport) program.

- This project is maintained by `@notyourfather#7816` and `@Trackpad#1234`.

- However, it would not have been possible without Monstrofil's [replays_unpack](https://github.com/Monstrofil/replays_unpack)!

- A minimal Discord bot wrapper is available [here](https://github.com/WoWs-Builder-Team/minimap_renderer_bot).

- One with additional features is available [here](https://github.com/padtrack/track).
