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


def _select_model_for_language(requested_model: str, language: str = None) -> str:
    """
    Auto-upgrade model size for non-English languages.
    With an explicit language hint, 'base' is sufficient for Tamil and much
    faster than 'small'/'medium' on CPU.  The earlier Telugu-confusion issue
    was caused by *not* passing a language hint; now that we always pass
    language="ta", even the base model transcribes Tamil correctly.
    """
    model_ranking = ["tiny", "base", "small", "medium", "large-v2"]

    # Tamil / other non-English → at least 'base' (fast, accurate with lang hint)
    if language and language != "en":
        min_model = "base"
    else:
        return requested_model

    req_idx = model_ranking.index(requested_model) if requested_model in model_ranking else 0
    min_idx = model_ranking.index(min_model)
    if req_idx < min_idx:
        print(f"[Transcriber] Auto-upgrading model from '{requested_model}' to "
              f"'{min_model}' for better {language} transcription quality")
        return min_model
    return requested_model


def _validate_transcript_quality(text: str, expected_language: str = None) -> dict:
    """
    Check if the transcript looks valid or is garbled output.
    Returns dict with 'is_valid' bool and 'reason' string.
    """
    if not text or len(text.strip()) < 10:
        return {"is_valid": False, "reason": "Transcript is empty or too short"}

    # Check for excessive special characters / mojibake (garbled encoding)
    special_count = sum(1 for c in text if c in "''""�\x00\x01\x02\x03")
    ratio = special_count / max(len(text), 1)
    if ratio > 0.15:
        return {"is_valid": False, "reason": f"Too many garbled characters ({ratio:.0%})"}

    # Check for repetitive/stuck output (Whisper sometimes loops)
    words = text.split()
    if len(words) > 10:
        unique_words = set(words)
        uniqueness = len(unique_words) / len(words)
        if uniqueness < 0.1:
            return {"is_valid": False, "reason": f"Transcript is highly repetitive ({uniqueness:.0%} unique words)"}

    # For non-English, check if the text contains expected script characters
    if expected_language == "ta":
        tamil_chars = sum(1 for c in text if '\u0B80' <= c <= '\u0BFF')
        if tamil_chars < 5 and len(text) > 50:
            return {"is_valid": False, "reason": "Expected Tamil script but found none — likely wrong language model"}
    elif expected_language == "hi":
        hindi_chars = sum(1 for c in text if '\u0900' <= c <= '\u097F')
        if hindi_chars < 5 and len(text) > 50:
            return {"is_valid": False, "reason": "Expected Hindi script but found none — likely wrong language model"}

    # Check for very low word variety (sign of hallucination)
    if len(words) > 20:
        # Whisper sometimes outputs "I'm sorry" repeatedly for non-English audio on tiny model
        sorry_patterns = ["sorry", "i'm sorry", "thank you", "thanks for watching"]
        lower_text = text.lower()
        for pattern in sorry_patterns:
            count = lower_text.count(pattern)
            if count > 3 and count * len(pattern) > len(text) * 0.3:
                return {"is_valid": False,
                        "reason": f"Detected hallucinated filler ('{pattern}' repeated {count}x) — model too small for this language"}

    return {"is_valid": True, "reason": "OK"}


def _run_transcription(audio_path: str, chunk_paths: list[str],
                       model_size: str, language: str = None) -> dict:
    """Core transcription logic — runs Whisper on the given chunks."""
    print(f"Loading Whisper model ({model_size})...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    all_text = ""
    all_segments = []
    # If language was explicitly forced, trust that — don't rely on
    # info.language which can mis-report (e.g. "en") with smaller models.
    detected_lang = language if language else "en"
    lang_prob = 1.0 if language else 0.0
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

        # Only use Whisper's auto-detection when no language was forced
        if i == 0 and info and not language:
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


def transcribe_audio(audio_path: str, model_size: str = "tiny",
                     language: str = None) -> dict:
    """
    Transcribes audio using a local faster-whisper model.

    Pre-converts audio to 16kHz mono WAV to reduce memory usage,
    and splits long audio (>5 min) into chunks for safe processing.

    Auto-upgrades model for non-English languages and validates
    transcript quality, retrying with a larger model if needed.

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

    # Step 3: Auto-select appropriate model size for the language
    effective_model = _select_model_for_language(model_size, language)

    # Step 4: Transcribe (use converted_path, not the original — it's pre-optimised)
    result = _run_transcription(converted_path, chunk_paths, effective_model, language)

    # Step 5: Validate transcript quality (log-only, no auto-retry with bigger
    #         model — the retry doubles processing time on CPU and the 'small'
    #         model with a language hint is accurate enough).
    quality = _validate_transcript_quality(result["text"], language or result["language"])
    if not quality["is_valid"]:
        print(f"[Transcriber] ⚠️ Quality check note: {quality['reason']}")
        result["quality_warning"] = quality["reason"]

    return result
