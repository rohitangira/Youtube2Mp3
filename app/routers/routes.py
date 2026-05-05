from fastapi import APIRouter, status
from app.api.download import download_youtube_mp3
from app.schemas.download import DownloadResponse

router = APIRouter()

@router.post("/download", response_model=DownloadResponse, status_code=status.HTTP_200_OK)
async def download_mp3(url: str):
    """
    Download MP3 from YouTube URL.
    
    - **url**: YouTube video URL
    - Returns success message
    """
    return download_youtube_mp3(url)