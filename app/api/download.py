from fastapi import HTTPException
import logging
import os
import yt_dlp

logger = logging.getLogger(__name__)


def download_youtube_mp3(url: str) -> dict:
    try:
        output_dir = os.path.abspath("../../audio_files")
        os.makedirs(output_dir, exist_ok=True)
        logger.info("Audio output directory: %s", output_dir)

        base_opts = {
            'outtmpl': os.path.join(output_dir, '%(title).80s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'web'],
                    'player_skip': ['webpage', 'configs'],  # helps sometimes
                }
            },
            'noplaylist': True,
            'quiet': False,
            'retries': 3,
            'fragment_retries': 3,
            'geo_bypass': True,
            'nocheckcertificate': True,
        }

        formats_to_try = [
            'bestaudio/best',
            'bestaudio*',
            'best',
            'worst'
        ]

        last_error = None

        for fmt in formats_to_try:
            try:
                opts = {**base_opts, 'format': fmt}
                logger.info("Attempting download with format: %s", fmt)
                with yt_dlp.YoutubeDL(opts) as ydl:
                    info = ydl.extract_info(url, download=True)
                    filename = ydl.prepare_filename(info)
                mp3_file = os.path.splitext(filename)[0] + ".mp3"
                logger.info("Downloaded file saved as: %s", mp3_file)
                return {
                    "message": f"Downloaded using format: {fmt}",
                    "title": info.get("title"),
                    "file": mp3_file,
                    "output_dir": output_dir
                }

            except Exception as e:
                last_error = str(e)
                logger.warning("Download failed for format %s: %s", fmt, last_error)
                continue

        raise Exception(last_error)

    except Exception as e:
        logger.error("Download error: %s", str(e))
        raise HTTPException(
            status_code=400,
            detail=f"Failed to download MP3: {str(e)}"
        )