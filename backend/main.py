
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from httpx import HTTPError, HTTPStatusError

from media_processor import analyze_media_url
from download_service import download_media

app = FastAPI(
    title="MediaX API",
    description="MediaX Media Downloader Backend",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MediaRequest(BaseModel):
    url: str


@app.get("/")
def home():
    return {
        "message": "Welcome to MediaX API!",
        "status": "Backend is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/analyze")
def analyze_media(request: MediaRequest):
    return analyze_media_url(request.url)


@app.post("/download")
def download_media_api(request: MediaRequest):
    try:
        return download_media(request.url)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except HTTPStatusError as error:
        raise HTTPException(
            status_code=502,
            detail=f"External website returned HTTP {error.response.status_code}."
        )

    except HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to the external website."
        )

    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Unable to save the downloaded file."
        )


@app.get("/files/{filename}")
def view_downloaded_file(filename: str):
    if Path(filename).name != filename:
        raise HTTPException(status_code=400, detail="Invalid filename.")

    download_folder = Path.home() / "Downloads" / "MediaX"
    file_path = download_folder / filename

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found.")

    return FileResponse(file_path)
