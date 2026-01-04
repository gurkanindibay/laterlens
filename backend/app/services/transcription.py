import os
from openai import OpenAI
import math
import subprocess
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# OpenAI Whisper limit is 25MB. We'll use 20MB chunks to be safe.
CHUNK_SIZE_MB = 20

def transcribe_audio(file_path: str) -> str:
    """
    Transcribes audio file using OpenAI Whisper API.
    Handles large files by chunking.
    """
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    
    if file_size_mb <= CHUNK_SIZE_MB:
        return _transcribe_chunk(file_path)
    
    # Chunking required
    return _transcribe_large_file(file_path)

def _transcribe_chunk(file_path: str) -> str:
    with open(file_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1", 
            file=audio_file
        )
    return transcript.text

def _transcribe_large_file(file_path: str) -> str:
    # Get duration using ffprobe
    duration_cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration", 
        "-of", "default=noprint_wrappers=1:nokey=1", file_path
    ]
    try:
        duration = float(subprocess.check_output(duration_cmd).decode().strip())
    except Exception as e:
        print(f"Error getting duration: {e}")
        raise e

    chunk_duration = 10 * 60 # 10 minutes
    chunks = math.ceil(duration / chunk_duration)
    
    full_transcript = []
    
    for i in range(chunks):
        start_time = i * chunk_duration
        chunk_filename = f"{file_path}_chunk_{i}.mp3"
        
        # ffmpeg -i input.mp3 -ss start -t duration -c copy output.mp3
        # We re-encode to ensure valid mp3 chunks
        split_cmd = [
            "ffmpeg", "-y", "-i", file_path, 
            "-ss", str(start_time), 
            "-t", str(chunk_duration),
            "-vn", "-acodec", "libmp3lame", "-q:a", "4", # Standard quality
            chunk_filename
        ]
        
        try:
            subprocess.run(split_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            text = _transcribe_chunk(chunk_filename)
            full_transcript.append(text)
        except subprocess.CalledProcessError as e:
            print(f"Error splitting audio chunk {i}: {e}")
        finally:
            if os.path.exists(chunk_filename):
                os.remove(chunk_filename)
                
    return " ".join(full_transcript)
