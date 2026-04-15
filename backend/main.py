import asyncio
import threading
import shutil ,re ,os
from gtts import gTTS
import Jetson.GPIO as GPIO
from typing import Optional
from datetime import datetime
from pydub import AudioSegment
import speech_recognition as sr
from playsound import playsound
from fastapi import FastAPI, File, UploadFile ,Form
from starlette.middleware.cors import CORSMiddleware

app = FastAPI()
r = sr.Recognizer()

print("-"*75)
print("Starting deterrent_controller at ", datetime.now())

app = FastAPI()
GPIO.setmode(GPIO.BCM)
gpio_pin = 17
GPIO.setup(gpio_pin, GPIO.OUT)
GPIO.output(gpio_pin, GPIO.LOW)

origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

audio_lock = threading.Lock()

audioFilesFolder = '/home/jetson/Downloads/deterrents/audio_files'
os.makedirs("voice_files", exist_ok=True)

@app.get("/play/{audio}")
async def play(audio: str):
    folderpath = '/home/jetson/Downloads/deterrents/audio_files'
    file = f'{folderpath}/{audio}.mp3'

    if not os.path.exists(file):
        return {"message": f"{audio}.mp3 File not found"}

    if audio_lock.locked():
        return {"message": "Another audio is currently playing. Please try again later."}

    try:
        with audio_lock:
            GPIO.output(gpio_pin, GPIO.HIGH)
            await asyncio.sleep(1)
            playsound(file)
            await asyncio.sleep(1)
            print(f"{datetime.now()}: Played {audio}.mp3 successfully")
            return {"status_code":200,"status":"success","message": "Siren playing is completed"}
    except Exception as e:
        return {"message": f"An error occurred: {e}"}
    finally:
        GPIO.output(gpio_pin, GPIO.LOW)

@app.post("/upload_audio")
async def upload_audio(file: UploadFile = File(None), input_text: str = Form(None)):
    try:
        if file and input_text:
            return {"status_code":500,"status":"failed","message": "Please provide either an audio file or text input, not both."}
        
        elif not file and not input_text:
            return {"status_code":500,"status":"failed","message": "Please provide either an audio file or text input."}
    
        if audio_lock.locked():
            return {"status_code":500,"status":"failed","message": "Another audio is currently playing. Please try again later."}

        elif file:
            file_path = f"./voice_files/{file.filename.split('.')[0]}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.wav"
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            audio = AudioSegment.from_file(file_path)
            audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
            audio.export(file_path, format="wav")
            print(f"File saved at: {file_path}")

            with sr.AudioFile(file_path) as source:
                audio = r.record(source)
            print("Processing audio...")

            text = r.recognize_google(audio)
            text = re.sub(r' {2,}', ',', text)
            print("Transcribed text:", text)
    
            tts = gTTS(text)
            filepath = f"{audioFilesFolder}/finalAudio-{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.mp3"
            tts.save(filepath)
            try:
                with audio_lock:
                    GPIO.output(gpio_pin, GPIO.HIGH)
                    await asyncio.sleep(1)
                    playsound(filepath)
                    await asyncio.sleep(1)
                    print(f"{datetime.now()}: Played {filepath} successfully")
                    return {"status_code":200,"status":"success","message": "Audio processed successfully", "transcribed_text": text}
            finally:
                GPIO.output(gpio_pin, GPIO.LOW)
            
        
        elif input_text :
            tts = gTTS(input_text)
            filepath = f"{audioFilesFolder}/finalAudio-{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.mp3"
            tts.save(filepath)
            try:
                with audio_lock:
                    GPIO.output(gpio_pin, GPIO.HIGH)
                    await asyncio.sleep(1)
                    playsound(filepath)
                    await asyncio.sleep(1)
                    print(f"{datetime.now()}: Played {filepath} successfully")
                    return {"status_code":200,"status":"success","message": "Audio processed successfully", "transcribed_text": input_text}
            finally:
                GPIO.output(gpio_pin, GPIO.LOW)
            
        return {"message": "Please provide either an audio file or text input, not both."}
  
    except Exception as e:
        return {"message": "An error occurred", "error": str(e)}

@app.on_event("shutdown")
async def on_shutdown():
    GPIO.cleanup()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3008)