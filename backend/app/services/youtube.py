import os
import yt_dlp
from googleapiclient.discovery import build
from dotenv import load_dotenv
import uuid

load_dotenv()

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
AUDIO_DOWNLOAD_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "audio")

if not os.path.exists(AUDIO_DOWNLOAD_PATH):
    os.makedirs(AUDIO_DOWNLOAD_PATH)

def get_youtube_client():
    if not YOUTUBE_API_KEY:
        # For MVP, we might rely on yt-dlp for metadata if API key is missing
        return None
    return build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

def get_video_metadata(video_url: str):
    """
    Fetches metadata for a YouTube video.
    Tries to use YouTube Data API first, falls back to yt-dlp.
    """
    video_id = extract_video_id(video_url)
    
    # Try API first
    youtube = get_youtube_client()
    if youtube and video_id:
        try:
            request = youtube.videos().list(
                part="snippet,contentDetails",
                id=video_id
            )
            response = request.execute()
            if response["items"]:
                item = response["items"][0]
                snippet = item["snippet"]
                content_details = item["contentDetails"]
                return {
                    "source_id": video_id,
                    "title": snippet["title"],
                    "author": snippet["channelTitle"],
                    "duration": parse_duration(content_details["duration"]), # Need a parser
                    "source_url": video_url
                }
        except Exception as e:
            print(f"YouTube API failed: {e}")

    # Fallback to yt-dlp
    try:
        with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
            info = ydl.extract_info(video_url, download=False)
            return {
                "source_id": info.get("id"),
                "title": info.get("title"),
                "author": info.get("uploader"),
                "duration": info.get("duration"),
                "source_url": video_url
            }
    except Exception as e:
        print(f"yt-dlp metadata fetch failed: {e}")
        return None

def download_audio(video_url: str) -> str:
    """
    Downloads audio from a YouTube video using yt-dlp.
    Returns the path to the downloaded file.
    """
    file_id = str(uuid.uuid4())
    output_template = os.path.join(AUDIO_DOWNLOAD_PATH, f"{file_id}.%(ext)s")
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': output_template,
        'quiet': True
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([video_url])
    
    # The file will be .mp3 because of postprocessor
    final_path = os.path.join(AUDIO_DOWNLOAD_PATH, f"{file_id}.mp3")
    if os.path.exists(final_path):
        return final_path
    return None

def extract_video_id(url: str):
    # Simple extraction, can be improved
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0]
    return None

def parse_duration(duration_str: str):
    # ISO 8601 duration parser (PT1H2M10S)
    import isodate
    try:
        duration = isodate.parse_duration(duration_str)
        return int(duration.total_seconds())
    except:
        return 0
