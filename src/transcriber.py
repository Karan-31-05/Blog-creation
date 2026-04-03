from faster_whisper import WhisperModel
import os
import tempfile
import subprocess
import math


def _convert_to_whisper_format(audio_path: str) -> str:
    """
    Convert any audio/video to 16kHz mono WAV — the exact format Whisper expects.
    This prevents Whisper from creating huge float64 arrays internally.
    """
    output_path = os.path.join(tempfile.gettempdir(), "whisper_input.wav")

    # Use ffmpeg directly (comes with faster-whisper / yt-dlp)
    cmd = [
        "ffmpeg", "-y",            # overwrite
        "-i", audio_path,          # input
        "-ar", "16000",            # 16kHz sample rate (Whisper's native)
        "-ac", "1",                # mono channel
        "-c:a", "pcm_s16le",       # 16-bit PCM (small, fast)
        "-loglevel", "error",
        output_path,
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=120)
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            print(f"[Transcriber] Converted to 16kHz mono WAV ({os.path.getsize(output_path) // 1024} KB)")
            return output_path
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"[Transcriber] ffmpeg conversion failed: {e}, using original file")

    return audio_path


def _split_audio(audio_path: str, chunk_minutes: int = 5) -> list[str]:
    """
    Split a long audio file into smaller chunks using ffmpeg.
    Returns list of chunk file paths.
    """
    # Get duration using ffprobe
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", audio_path],
            capture_output=True, text=True, timeout=30
        )
        duration = float(result.stdout.strip())
    except Exception:
        # If we can't get duration, just return the original file
        return [audio_path]

    chunk_seconds = chunk_minutes * 60

    # If shorter than 1 chunk, no need to split
    if duration <= chunk_seconds + 30:  # 30s buffer
        return [audio_path]

    num_chunks = math.ceil(duration / chunk_seconds)
    print(f"[Transcriber] Video is {duration:.0f}s long — splitting into {num_chunks} chunks of {chunk_minutes}min each")

    chunk_paths = []
    for i in range(num_chunks):
        start = i * chunk_seconds
        chunk_path = os.path.join(tempfile.gettempdir(), f"whisper_chunk_{i}.wav")

        cmd = [
            "ffmpeg", "-y",
            "-i", audio_path,
            "-ss", str(start),
            "-t", str(chunk_seconds),
            "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le",
            "-loglevel", "error",
            chunk_path,
        ]
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=120)
            if os.path.exists(chunk_path) and os.path.getsize(chunk_path) > 0:
                chunk_paths.append(chunk_path)
        except Exception as e:
            print(f"[Transcriber] Chunk {i} failed: {e}")

    return chunk_paths if chunk_paths else [audio_path]


def transcribe_audio(audio_path: str, model_size: str = "tiny",
                     language: str = None) -> dict:
    """
    Transcribes audio using a local faster-whisper model.

    Pre-converts audio to 16kHz mono WAV to reduce memory usage,
    and splits long audio (>5 min) into chunks for safe processing.

    Returns dict with:
        - text: Full transcript string
        - language: Detected language code
        - language_probability: Confidence of language detection
        - segments: List of segment dicts with timing info
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    # Step 1: Convert to 16kHz mono WAV
    print("Pre-processing audio for Whisper...")
    converted_path = _convert_to_whisper_format(audio_path)

    # Step 2: Split if longer than 5 minutes
    chunk_paths = _split_audio(converted_path, chunk_minutes=5)

    # Step 3: Load Whisper model
    print(f"Loading Whisper model ({model_size})...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    # Step 4: Transcribe each chunk
    all_text = ""
    all_segments = []
    detected_lang = "en"
    lang_prob = 0.0
    time_offset = 0.0

    for i, chunk_path in enumerate(chunk_paths):
        if len(chunk_paths) > 1:
            print(f"Transcribing chunk {i + 1}/{len(chunk_paths)}...")
        else:
            print("Transcribing...")

        transcribe_opts = {"beam_size": 5}
        if language:
            transcribe_opts["language"] = language

        segments_gen, info = model.transcribe(chunk_path, **transcribe_opts)

        # Use first chunk's language detection
        if i == 0 and info:
            detected_lang = info.language
            lang_prob = info.language_probability

        for segment in segments_gen:
            all_text += segment.text + " "
            all_segments.append({
                "start": segment.start + time_offset,
                "end": segment.end + time_offset,
                "text": segment.text.strip(),
            })

        # Update time offset for next chunk
        if all_segments:
            time_offset = all_segments[-1]["end"]

    print(f"Detected language: {detected_lang} ({lang_prob:.1%})")

    return {
        "text": all_text.strip(),
        "language": detected_lang,
        "language_probability": lang_prob,
        "segments": all_segments,
        "duration_seconds": all_segments[-1]["end"] if all_segments else 0,
    }
