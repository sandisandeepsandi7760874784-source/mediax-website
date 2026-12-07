
import ipaddress
import socket
from pathlib import Path
from urllib.parse import urlparse, unquote

import httpx


ALLOWED_HOSTS = {
    "www.w3.org",
    "www.w3schools.com",
    "interactive-examples.mdn.mozilla.net",
    "images.unsplash.com"
}

ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/gif": ".gif",
    "image/webp": ".webp",
    "video/mp4": ".mp4",
    "video/webm": ".webm"
}

MAX_FILE_SIZE = 50 * 1024 * 1024


def download_media(url: str):
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()

    if parsed.scheme != "https" or host not in ALLOWED_HOSTS:
        raise ValueError("This website is not currently supported.")

    addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])
        if not ip.is_global:
            raise ValueError("This website address is not allowed.")

    download_folder = Path.home() / "Downloads" / "MediaX"
    download_folder.mkdir(parents=True, exist_ok=True)

    with httpx.Client(timeout=20, follow_redirects=False) as client:
        with client.stream("GET", url) as response:
            response.raise_for_status()

            content_type = response.headers.get(
                "content-type", ""
            ).split(";")[0].lower()

            extension = ALLOWED_TYPES.get(content_type)

            if not extension:
                raise ValueError("Unsupported media file type.")

            content_length = response.headers.get("content-length")

            if content_length and int(content_length) > MAX_FILE_SIZE:
                raise ValueError("File is larger than 50 MB.")

            filename = Path(unquote(parsed.path)).name
            filename = Path(filename).stem or "media"

            filename = "".join(
                c for c in filename
                if c.isalnum() or c in ("-", "_")
            )[:60] or "media"

            destination = download_folder / f"{filename}{extension}"
            counter = 1

            while destination.exists():
                destination = download_folder / f"{filename}_{counter}{extension}"
                counter += 1

            temporary_file = destination.with_suffix(
                destination.suffix + ".part"
            )
            total_size = 0

            try:
                with temporary_file.open("wb") as file:
                    for chunk in response.iter_bytes():
                        total_size += len(chunk)

                        if total_size > MAX_FILE_SIZE:
                            raise ValueError("File is larger than 50 MB.")

                        file.write(chunk)

                temporary_file.replace(destination)

            except Exception:
                temporary_file.unlink(missing_ok=True)
                raise

    return {
        "status": "success",
        "filename": destination.name,
        "saved_to": str(destination),
        "size_bytes": total_size,
        "message": "Media downloaded successfully."
    }
