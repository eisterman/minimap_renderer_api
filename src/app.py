"""
Flask API for Minimap Renderer
Provides HTTP endpoints for uploading replays and downloading generated videos.
"""

import json
import os
import uuid
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

from renderer.render import Renderer
from renderer.utils import LOGGER
from replay_parser import ReplayParser

# Initialize Flask app
app = Flask(__name__)

# Enable CORS (allow all origins)
CORS(app)

# Configuration
app.config["UPLOAD_FOLDER"] = os.getenv("UPLOAD_FOLDER", "uploads")
app.config["OUTPUT_FOLDER"] = os.getenv("OUTPUT_FOLDER", "outputs")
app.config["MAX_CONTENT_LENGTH"] = int(
    os.getenv("MAX_CONTENT_LENGTH", 100 * 1024 * 1024)
)  # 100MB default
app.config["API_KEY"] = os.getenv("API_KEY")

# Ensure directories exist
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["OUTPUT_FOLDER"], exist_ok=True)

# Validate API_KEY is set
if not app.config["API_KEY"]:
    raise ValueError("API_KEY environment variable must be set")

LOGGER.info(f"Flask app initialized with upload folder: {app.config['UPLOAD_FOLDER']}")
LOGGER.info(f"Flask app initialized with output folder: {app.config['OUTPUT_FOLDER']}")


def allowed_file(filename):
    """Check if file is a .wowsreplay file."""
    return filename.lower().endswith(".wowsreplay")


def require_api_key(f):
    """Decorator to require API key authentication."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get("X-API-Key")

        if not api_key:
            LOGGER.warning(
                f"Authentication failed: Missing API key from {request.remote_addr}"
            )
            return jsonify(
                {"status": "error", "message": "Missing X-API-Key header"}
            ), 401

        if api_key != app.config["API_KEY"]:
            LOGGER.warning(
                f"Authentication failed: Invalid API key from {request.remote_addr}"
            )
            return jsonify({"status": "error", "message": "Invalid API key"}), 401

        return f(*args, **kwargs)

    return decorated_function


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint - no authentication required."""
    return jsonify(
        {"status": "healthy", "service": "minimap-renderer-api", "version": "1.0.0"}
    ), 200


@app.route("/api/render", methods=["POST"])
@require_api_key
def render_replay():
    """
    Upload and process a replay file.
    Returns the URL of the generated video.
    """
    # Check if file is in request
    if "file" not in request.files:
        return jsonify({"status": "error", "message": "No file part in request"}), 400

    file = request.files["file"]

    # Check if file is selected
    if file.filename == "":
        return jsonify({"status": "error", "message": "No file selected"}), 400

    # Check if file is allowed
    if not allowed_file(file.filename):
        return jsonify(
            {
                "status": "error",
                "message": "Invalid file type. Only .wowsreplay files are allowed",
            }
        ), 400

    # Generate unique filename
    original_filename = secure_filename(file.filename)
    unique_id = str(uuid.uuid4())[:8]
    base_name = Path(original_filename).stem
    filename = f"{base_name}_{unique_id}.wowsreplay"

    # Save uploaded file
    upload_path = Path(app.config["UPLOAD_FOLDER"]) / filename
    file.save(str(upload_path))
    LOGGER.info(f"Saved uploaded replay to: {upload_path}")

    try:
        # Process the replay file (same logic as src/render.py)
        with open(upload_path, "rb") as f:
            LOGGER.info("Parsing the replay file...")
            replay_info = ReplayParser(f, strict=True, raw_data_output=False).get_info()

            client_version = replay_info["open"]["clientVersionFromExe"]
            LOGGER.info(f"Replay has version {client_version}")

            LOGGER.info("Rendering the replay file...")
            renderer = Renderer(
                replay_info["hidden"]["replay_data"],
                logs=True,
                enable_chat=True,
                use_tqdm=False,  # Disable progress bar for API
            )

            # Generate output filenames
            output_base = f"{base_name}_{unique_id}"
            video_filename = f"{output_base}.mp4"
            builds_filename = f"{output_base}-builds.json"

            video_path = Path(app.config["OUTPUT_FOLDER"]) / video_filename
            builds_path = Path(app.config["OUTPUT_FOLDER"]) / builds_filename

            # Save player builds
            with open(builds_path, "w") as fp:
                json.dump(renderer.get_player_build(), fp, indent=4)

            # Render video
            renderer.start(str(video_path))
            LOGGER.info(f"Video rendered successfully: {video_path}")

            return jsonify(
                {
                    "status": "success",
                    "message": "Replay processed successfully",
                    "video_url": f"/outputs/{video_filename}",
                    "builds_url": f"/outputs/{builds_filename}",
                    "replay_url": f"/uploads/{filename}",
                    "metadata": {
                        "filename": original_filename,
                        "client_version": client_version,
                        "unique_id": unique_id,
                    },
                }
            ), 200

    except ValueError as e:
        LOGGER.error(f"Invalid replay file: {e}")
        return jsonify(
            {"status": "error", "message": f"Invalid replay file: {str(e)}"}
        ), 400

    except Exception as e:
        LOGGER.error(f"Error processing replay: {e}", exc_info=True)
        return jsonify(
            {"status": "error", "message": f"Error processing replay: {str(e)}"}
        ), 500


def _list_folder(folder_path: str) -> list[dict]:
    """Return a list of file info dicts for every file in *folder_path*."""
    folder = Path(folder_path)
    entries = []
    for item in sorted(folder.iterdir()):
        if item.is_file():
            mtime = item.stat().st_mtime
            entries.append(
                {
                    "filename": item.name,
                    "last_modified": datetime.fromtimestamp(
                        mtime, tz=timezone.utc
                    ).isoformat(),
                }
            )
    return entries


@app.route("/uploads/", methods=["GET"])
@require_api_key
def list_uploads():
    """List all uploaded replay files with their last-modified timestamp."""
    files = _list_folder(app.config["UPLOAD_FOLDER"])
    return jsonify({"status": "success", "files": files}), 200


@app.route("/outputs/", methods=["GET"])
@require_api_key
def list_outputs():
    """List all generated output files with their last-modified timestamp."""
    files = _list_folder(app.config["OUTPUT_FOLDER"])
    return jsonify({"status": "success", "files": files}), 200


@app.route("/uploads/<filename>", methods=["GET"])
@require_api_key
def download_replay(filename):
    """Download uploaded replay file."""
    return send_from_directory(
        app.config["UPLOAD_FOLDER"], filename, as_attachment=True
    )


@app.route("/outputs/<filename>", methods=["GET"])
@require_api_key
def download_output(filename):
    """Download generated video or builds JSON file."""
    return send_from_directory(
        app.config["OUTPUT_FOLDER"], filename, as_attachment=True
    )


# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"status": "error", "message": "Resource not found"}), 404


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large errors."""
    max_size_mb = app.config["MAX_CONTENT_LENGTH"] / (1024 * 1024)
    return jsonify(
        {
            "status": "error",
            "message": f"File too large. Maximum size is {max_size_mb:.0f}MB",
        }
    ), 413


@app.errorhandler(500)
def internal_server_error(error):
    """Handle internal server errors."""
    LOGGER.error(f"Internal server error: {error}", exc_info=True)
    return jsonify({"status": "error", "message": "Internal server error"}), 500


if __name__ == "__main__":
    # Development server
    debug_mode = os.getenv("FLASK_ENV") == "development"
    port = int(os.getenv("PORT", 5000))

    LOGGER.info(f"Starting Flask server on port {port} (debug={debug_mode})")
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
