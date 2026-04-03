import yt_dlp
import os
import tempfile

COOKIES_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "cookies.txt")


def _base_opts() -> dict:
    """Common yt-dlp options."""
    temp_dir = tempfile.gettempdir()
    return {
        # More flexible format: try audio-only first, then any format
        'format': 'bestaudio/best',
        'format_sort': ['aext'],
        'outtmpl': os.path.join(temp_dir, '%(id)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        # If FFmpeg fails, still keep the downloaded file
        'keepvideo': True,
        'quiet': True,
        'no_warnings': True,
        # Spoof a real browser user-agent
        'http_headers': {
            'User-Agent': (
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/131.0.0.0 Safari/537.36'
            ),
        },
    }


import glob


def _find_downloaded_file(temp_dir: str, video_id: str) -> str:
    """Find the actual downloaded file regardless of extension."""
    # Prefer mp3 if FFmpeg conversion succeeded
    mp3 = os.path.join(temp_dir, f"{video_id}.mp3")
    if os.path.exists(mp3):
        return mp3
    # Otherwise find any file with this video ID
    pattern = os.path.join(temp_dir, f"{video_id}.*")
    matches = glob.glob(pattern)
    if matches:
        return matches[0]
    raise FileNotFoundError(f"Downloaded file not found for video {video_id}")


def download_youtube_audio(url: str, browser: str = "edge",
                           cookies_file_path: str | None = None) -> str:
    """
    Downloads audio from a YouTube URL using yt-dlp.
    Tries multiple strategies in order:
      1. With uploaded cookies.txt (if provided)
      2. With project cookies.txt
      3. With browser cookies
      4. Without any cookies (basic attempt)
    """
    temp_dir = tempfile.gettempdir()
    errors = []

    # --- Strategy 1: Uploaded cookies file ---
    if cookies_file_path and os.path.exists(cookies_file_path):
        try:
            opts = _base_opts()
            opts['cookiefile'] = cookies_file_path
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                return _find_downloaded_file(temp_dir, info['id'])
        except Exception as e:
            errors.append(f"Cookies file: {e}")

    # --- Strategy 2: Project cookies.txt ---
    if os.path.exists(COOKIES_FILE):
        try:
            opts = _base_opts()
            opts['cookiefile'] = COOKIES_FILE
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                return _find_downloaded_file(temp_dir, info['id'])
        except Exception as e:
            errors.append(f"Project cookies.txt: {e}")

    # --- Strategy 3: Browser cookies ---
    if browser:
        try:
            opts = _base_opts()
            opts['cookiesfrombrowser'] = (browser,)
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                return _find_downloaded_file(temp_dir, info['id'])
        except Exception as e:
            errors.append(f"Browser ({browser}) cookies: {e}")

    # --- Strategy 4: No cookies (basic attempt) ---
    try:
        opts = _base_opts()
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            return _find_downloaded_file(temp_dir, info['id'])
    except Exception as e:
        errors.append(f"No cookies: {e}")

    # All strategies failed
    raise RuntimeError(
        "All download strategies failed.\n\n"
        + "\n".join(f"• {err}" for err in errors)
        + "\n\n💡 **Fix:** Install the 'Get cookies.txt LOCALLY' browser extension, "
        "export cookies from youtube.com, and upload the file above."
    )
