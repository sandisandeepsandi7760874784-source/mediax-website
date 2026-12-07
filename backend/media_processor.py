
from urllib.parse import urlparse
from pathlib import PurePosixPath

IMAGE_EXTENSIONS = {
    ".jpg": "Image",
    ".jpeg": "Image",
    ".png": "Image",
    ".gif": "Image",
    ".webp": "Image"
}

VIDEO_EXTENSIONS = {
    ".mp4": "Video",
    ".webm": "Video",
    ".mov": "Video"
}

AUDIO_EXTENSIONS = {
    ".mp3": "Audio",
    ".wav": "Audio",
    ".ogg": "Audio"
}


def analyze_media_url(url: str):
    url = url.strip()

    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return {
                "status": "error",
                "message": "Please enter a valid HTTP or HTTPS URL."
            }

        if not parsed.hostname:
            return {
                "status": "error",
                "message": "Invalid website address."
            }

        extension = PurePosixPath(parsed.path).suffix.lower()

        media_type = (
            IMAGE_EXTENSIONS.get(extension)
            or VIDEO_EXTENSIONS.get(extension)
            or AUDIO_EXTENSIONS.get(extension)
            or "Unknown"
        )

        return {
            "status": "success",
            "platform": parsed.hostname,
            "media_type": media_type,
            "file_extension": extension or "Unknown",
            "message": "URL validation and file extension detection completed."
        }

    except ValueError:
        return {
            "status": "error",
            "message": "Unable to analyze this URL."
        }
