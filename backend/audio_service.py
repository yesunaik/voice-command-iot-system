
from pathlib import Path

from gtts import gTTS
from playsound import playsound


def generate_speech(text: str, output_path: Path) -> Path:
    """
    Convert text into an MP3 audio file.
    """

    text = text.strip()

    if not text:
        raise ValueError("Text cannot be empty.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    tts = gTTS(text=text, lang="en")
    tts.save(str(output_path))

    return output_path


def play_audio(audio_path: Path) -> None:
    """
    Play an existing audio file.
    """

    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    playsound(str(audio_path))
