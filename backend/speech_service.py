import speech_recognition as sr
from pathlib import Path


def transcribe_audio(audio_path: Path) -> str:
    """
    Convert an audio file into text using Google Speech Recognition.
    """

    recognizer = sr.Recognizer()

    with sr.AudioFile(str(audio_path)) as source:
        audio_data = recognizer.record(source)

    try:
        recognized_text = recognizer.recognize_google(audio_data)
        return recognized_text

    except sr.UnknownValueError:
        raise ValueError("Speech could not be understood.")

    except sr.RequestError as error:
        raise RuntimeError(
            f"Speech recognition service unavailable: {error}"
        )