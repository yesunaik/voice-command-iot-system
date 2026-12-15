
import asyncio
import re
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydub import AudioSegment

from backend.audio_service import generate_speech, play_audio
from backend.speech_service import transcribe_audio


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent
VOICE_FILES_DIR = PROJECT_ROOT / "voice_files"
AUDIO_FILES_DIR = PROJECT_ROOT / "audio_files"

VOICE_FILES_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_FILES_DIR.mkdir(parents=True, exist_ok=True)

MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_TEXT_LENGTH = 5000

SUPPORTED_AUDIO_TYPES = {
    "audio/webm": ".webm",
    "audio/ogg": ".ogg",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
    "audio/mpeg": ".mp3",
    "audio/mp4": ".m4a",
    "audio/aac": ".aac",
}

app = FastAPI(
    title="EdgeVoice API",
    description="Network-based voice communication and audio playback API",
    version="1.0.0",
)

playback_lock = asyncio.Lock()


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def play_audio_safely(audio_path: Path):
    """Play audio without blocking the FastAPI event loop."""

    if playback_lock.locked():
        raise HTTPException(
            status_code=409,
            detail="Another audio is currently playing. Please try again later.",
        )

    await playback_lock.acquire()

    try:
        await asyncio.to_thread(play_audio, audio_path)
    finally:
        playback_lock.release()


@app.get("/")
async def root():
    return {
        "status": "success",
        "message": "EdgeVoice API is running",
    }


@app.get("/play/{audio}")
async def play_existing_audio(audio: str):
    """Play an existing MP3 file from the audio_files directory."""

    if not re.fullmatch(r"[A-Za-z0-9_-]+", audio):
        raise HTTPException(
            status_code=400,
            detail="Invalid audio file name.",
        )

    audio_path = AUDIO_FILES_DIR / f"{audio}.mp3"

    if not audio_path.is_file():
        raise HTTPException(
            status_code=404,
            detail=f"{audio}.mp3 file not found.",
        )

    await play_audio_safely(audio_path)

    return {
        "status": "success",
        "message": f"{audio}.mp3 playback completed.",
    }


@app.post("/upload_audio")
async def upload_audio(
    file: UploadFile | None = File(default=None),
    input_text: str | None = Form(default=None),
):
    """Accept audio or text, convert to speech, and play the result."""

    if file is not None and input_text is not None:
        raise HTTPException(
            status_code=400,
            detail="Provide either an audio file or text, not both.",
        )

    if file is None and not input_text:
        raise HTTPException(
            status_code=400,
            detail="Please provide an audio file or text input.",
        )

    uploaded_path = None
    converted_path = None

    try:
        # Audio upload workflow
        if file is not None:

            content_type = (file.content_type or "").split(";")[0].lower()
            suffix = SUPPORTED_AUDIO_TYPES.get(content_type)

            if suffix is None:
                original_suffix = Path(file.filename or "").suffix.lower()

                allowed_suffixes = set(SUPPORTED_AUDIO_TYPES.values())

                if original_suffix not in allowed_suffixes:
                    raise HTTPException(
                        status_code=415,
                        detail="Unsupported audio format.",
                    )

                suffix = original_suffix

            uploaded_path = VOICE_FILES_DIR / f"{uuid.uuid4().hex}{suffix}"

            file_size = 0

            with uploaded_path.open("wb") as buffer:
                while chunk := await file.read(1024 * 1024):
                    file_size += len(chunk)

                    if file_size > MAX_UPLOAD_SIZE:
                        raise HTTPException(
                            status_code=413,
                            detail="Audio file exceeds the 10 MB limit.",
                        )

                    buffer.write(chunk)

            if file_size == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded audio file is empty.",
                )

            # Convert uploaded audio into standard WAV format
            converted_path = VOICE_FILES_DIR / f"{uuid.uuid4().hex}.wav"

            audio = AudioSegment.from_file(str(uploaded_path))

            audio = (
                audio
                .set_frame_rate(16000)
                .set_channels(1)
                .set_sample_width(2)
            )

            audio.export(str(converted_path), format="wav")

            # Speech-to-text
            recognized_text = await asyncio.to_thread(
                transcribe_audio,
                converted_path,
            )

            recognized_text = re.sub(r"\s{2,}", " ", recognized_text).strip()

            if not recognized_text:
                raise HTTPException(
                    status_code=422,
                    detail="No speech was recognized.",
                )

            text = recognized_text

        else:
            # Direct text workflow
            text = input_text.strip()

            if not text:
                raise HTTPException(
                    status_code=400,
                    detail="Text input cannot be empty.",
                )

            if len(text) > MAX_TEXT_LENGTH:
                raise HTTPException(
                    status_code=413,
                    detail="Text exceeds the 5000-character limit.",
                )

            recognized_text = text

        # Text-to-speech
        output_path = AUDIO_FILES_DIR / f"voice_{uuid.uuid4().hex}.mp3"

        await asyncio.to_thread(
            generate_speech,
            text,
            output_path,
        )

        # Audio playback
        await play_audio_safely(output_path)

        return {
            "status": "success",
            "message": "Audio processed and played successfully.",
            "transcribed_text": recognized_text,
        }

    except HTTPException:
        raise

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Audio processing failed: {error}",
        )

    finally:
        if uploaded_path and uploaded_path.exists():
            uploaded_path.unlink()

        if converted_path and converted_path.exists():
            converted_path.unlink()

        if file is not None:
            await file.close()


@app.on_event("shutdown")
async def on_shutdown():
    print("EdgeVoice API shutting down.")
