

# 🎤 Voice Command IoT System (Edge AI + FastAPI)

## 🚀 Overview
A real-time voice command system that allows users to send **voice or text messages** to an edge device (Jetson Nano / Raspberry Pi), which converts them into speech and plays audio output through connected speakers.

This project combines **speech recognition, text-to-speech, IoT control, and backend APIs** to build a smart voice-enabled automation system.

---

## 🔥 Key Features
- 🎙 Voice input recording from web interface
- 📝 Text-to-speech conversion using gTTS (natural US accent)
- 🔊 Audio playback on edge device speakers
- ⚡ Real-time processing using FastAPI
- 🔐 Thread-safe audio execution using locks
- 📡 Supports Jetson Nano, Orin Nano, Raspberry Pi

---

## 🧠 System Architecture


User → Web UI → FastAPI Server → Speech Processing → Audio Output (Speaker)


---

## 📁 Project Structure


- backend/main.py

- web/index.html


---

## ⚙️ Installation

### 1️⃣ Install dependencies

- pip3 install fastapi "uvicorn[standard]" SpeechRecognition gTTS starlette pydub playsound
- pip3 install --upgrade fastapi pydantic starlette uvicorn

### 2️⃣ Install system dependency
- sudo apt install flac
### ▶️ Run the Server
- uvicorn main:app --host 0.0.0.0 --port 3008
### 🌐 Usage
- Open the web UI (index.html)
- Record voice OR enter text
- Send request to server
- Device processes input and plays audio output

### 🛠️ Tech Stack

- Backend: Python, FastAPI
- AI Processing: SpeechRecognition, gTTS
- Frontend: HTML, JavaScript
- Hardware: Jetson Nano, Orin Nano, Raspberry Pi



### 👨‍💻 My Contribution
- Designed and developed FastAPI backend for real-time processing
- Implemented speech-to-text and text-to-speech pipeline
- Integrated audio playback with GPIO control
- Built web interface for voice and text input
- Deployed and tested system on edge devices

### 📈 Impact
- Enabled voice-based control of IoT devices
- Reduced manual interaction with systems
- Demonstrated real-time edge AI processing
- Built scalable and practical automation solution


### 🔗 Author

- Yesu Naik
- GitHub: https://github.com/yesunaik
- LinkedIn: https://linkedin.com/in/yesu-naik-749734246
---