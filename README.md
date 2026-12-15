# 🎤 EdgeVoice — Network-Based Voice Communication & Edge Audio Control System

## 🚀 Overview

EdgeVoice is a browser-based voice communication and audio processing application built with **Python, FastAPI, and JavaScript**.

Users can record voice messages through a web interface or enter text directly. The backend processes the input, converts speech into text when an audio recording is uploaded, generates speech using Text-to-Speech, and plays the resulting audio through speakers connected to the backend machine.

The project demonstrates audio processing, REST API development, and communication between a browser-based frontend and a Python backend.

## 🔥 Key Features

- 🎙 **Voice Recording:** Record audio directly through the browser microphone.
- 📤 **Audio Upload:** Upload recorded audio to the FastAPI backend.
- 🗣 **Speech-to-Text:** Convert uploaded speech into text using Google Speech Recognition.
- 📝 **Text Input:** Send text messages directly through the web interface.
- 🔊 **Text-to-Speech:** Generate MP3 audio using Google Text-to-Speech (gTTS).
- ▶️ **Audio Playback:** Play generated audio through the backend machine's speakers.
- ⚡ **REST API:** Handle audio and text processing through FastAPI endpoints.
- 🔒 **Playback Coordination:** Prevent overlapping audio playback requests.
- 📁 **Audio Management:** Store generated MP3 files and temporarily process uploaded recordings.

## 🧠 System Architecture

```text
              Browser Frontend
                     |
          +----------+----------+
          |                     |
     Voice Recording        Text Input
          |                     |
          +----------+----------+
                     |
                FastAPI Backend
                     |
          +----------+----------+
          |                     |
     Audio Upload           Text Input
          |                     |
     FFmpeg Conversion          |
          |                     |
   Speech Recognition           |
          |                     |
          +----------+----------+
                     |
                Text-to-Speech
                     |
                MP3 Generation
                     |
              Audio Playback
                     |
           Backend Machine Speakers
```

## 📁 Project Structure

```text
edgevoice-communication-system/
│
├── backend/
│   ├── main.py
│   ├── speech_service.py
│   └── audio_service.py
│
├── web/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── voice_files/       # Created automatically
├── audio_files/       # Created automatically
│
├── README.md
├── requirements.txt
└── .gitignore
```

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| API Server | Uvicorn |
| Speech Recognition | SpeechRecognition |
| Text-to-Speech | gTTS |
| Audio Conversion | FFmpeg, Pydub |
| Audio Playback | Playsound |
| Frontend | HTML, CSS, JavaScript |
| Browser Recording | MediaRecorder API |
| API Documentation | Swagger UI |

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yesunaik/edgevoice-communication-system.git
cd edgevoice-communication-system
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Install FFmpeg

FFmpeg is required to convert uploaded browser audio into WAV format.

**Windows:**

Install FFmpeg and add its `bin` directory to the system PATH.

**Ubuntu / Debian:**

```bash
sudo apt update
sudo apt install ffmpeg
```

Verify the installation:

```bash
ffmpeg -version
```

### 4. Start the Backend Server

Run this command from the project root directory:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 3008
```

Backend API:

```text
http://127.0.0.1:3008
```

Swagger API documentation:

```text
http://127.0.0.1:3008/docs
```

### 5. Start the Frontend

Open another terminal from the project root directory:

```bash
python -m http.server 5500 --directory web
```

Open the application in your browser:

```text
http://127.0.0.1:5500
```

Allow microphone access when prompted by the browser.

## 🔄 Application Workflow

### Voice Input Workflow

1. Start recording through the browser.
2. Record a voice message using the microphone.
3. Stop the recording and upload the audio.
4. Backend receives the uploaded audio.
5. FFmpeg converts it into standard WAV format.
6. Speech Recognition converts the audio into text.
7. gTTS generates an MP3 audio file.
8. The backend plays the generated audio.

### Text Input Workflow

1. Enter a text message in the web interface.
2. Send the message to the FastAPI backend.
3. Backend validates the input.
4. gTTS converts the text into an MP3 file.
5. The backend plays the generated audio.

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check backend status |
| GET | `/play/{audio}` | Play an existing audio file |
| POST | `/upload_audio` | Upload audio or submit text for processing |

Interactive API documentation is available at `/docs`.

## ⚠️ Requirements and Limitations

- Python 3.10 or later.
- FFmpeg must be installed and accessible through PATH.
- Internet connectivity is required for Google Speech Recognition and gTTS.
- Browser microphone access is required for voice recording.
- Audio playback happens on the machine running the backend, not directly in the browser.
- The default frontend API address is `127.0.0.1:3008`. For a separate edge device, configure the frontend to use that device's reachable network address.
- The current configuration is intended for local demonstration and should be secured before production deployment.

## 👨‍💻 My Contribution

- Designed and developed the FastAPI backend.
- Implemented audio upload and conversion workflows.
- Integrated speech-to-text and text-to-speech services.
- Implemented MP3 generation and backend audio playback.
- Developed a browser-based interface for voice recording and text input.
- Implemented API validation and coordinated audio playback requests.
- Tested the complete voice and text processing workflows on Windows.

## 👨‍💻 Author

**Yesu Naik**

- GitHub: https://github.com/yesunaik
- LinkedIn: https://linkedin.com/in/yesu-naik-749734246
