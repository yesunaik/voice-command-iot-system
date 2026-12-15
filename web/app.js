
const API_URL = "http://127.0.0.1:3008/upload_audio";

const recordBtn = document.getElementById("record");
const stopBtn = document.getElementById("stop");
const sendAudioBtn = document.getElementById("sendAudio");
const sendTextBtn = document.getElementById("sendText");
const textInput = document.getElementById("textInput");
const statusDiv = document.getElementById("status");

let mediaRecorder = null;
let audioChunks = [];
let recordedBlob = null;
let microphoneStream = null;
let isRecording = false;


// Display status messages
function showStatus(message) {
    statusDiv.textContent = message;
}


// Reset recording controls
function resetRecording() {
    if (microphoneStream) {
        microphoneStream.getTracks().forEach(track => track.stop());
        microphoneStream = null;
    }

    mediaRecorder = null;
    audioChunks = [];
    recordedBlob = null;
    isRecording = false;

    recordBtn.disabled = false;
    stopBtn.disabled = true;
    sendAudioBtn.disabled = true;
}


// Send data to FastAPI backend
async function sendToBackend(formData) {
    const response = await fetch(API_URL, {
        method: "POST",
        body: formData
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Request failed.");
    }

    return data;
}


// Start voice recording
recordBtn.addEventListener("click", async () => {
    try {
        if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
            throw new Error("Audio recording is not supported by this browser.");
        }

        microphoneStream = await navigator.mediaDevices.getUserMedia({
            audio: true
        });

        const supportedTypes = [
            "audio/webm;codecs=opus",
            "audio/webm",
            "audio/ogg;codecs=opus"
        ];

        const mimeType = supportedTypes.find(type =>
            MediaRecorder.isTypeSupported(type)
        );

        mediaRecorder = mimeType
            ? new MediaRecorder(microphoneStream, { mimeType })
            : new MediaRecorder(microphoneStream);

        audioChunks = [];
        recordedBlob = null;

        mediaRecorder.ondataavailable = event => {
            if (event.data && event.data.size > 0) {
                audioChunks.push(event.data);
            }
        };

        mediaRecorder.onstop = () => {
            const actualType = mediaRecorder.mimeType || "audio/webm";

            recordedBlob = new Blob(audioChunks, {
                type: actualType
            });

            microphoneStream?.getTracks().forEach(track => track.stop());
            microphoneStream = null;

            isRecording = false;
            recordBtn.disabled = false;
            stopBtn.disabled = true;
            sendAudioBtn.disabled = recordedBlob.size === 0;

            showStatus(
                recordedBlob.size > 0
                    ? "Recording completed. Ready to send."
                    : "Recording is empty. Please try again."
            );
        };

        mediaRecorder.start();
        isRecording = true;

        recordBtn.disabled = true;
        stopBtn.disabled = false;
        sendAudioBtn.disabled = true;

        showStatus("Recording in progress...");

    } catch (error) {
        resetRecording();
        showStatus(`Recording error: ${error.message}`);
    }
});


// Stop voice recording
stopBtn.addEventListener("click", () => {
    if (mediaRecorder && isRecording) {
        mediaRecorder.stop();
        stopBtn.disabled = true;
        showStatus("Finishing recording...");
    }
});


// Send recorded audio
sendAudioBtn.addEventListener("click", async () => {
    if (!recordedBlob || recordedBlob.size === 0) {
        showStatus("No recorded audio available.");
        return;
    }

    if (textInput.value.trim()) {
        showStatus("Please send either audio or text, not both.");
        return;
    }

    const extension = recordedBlob.type.includes("ogg")
        ? "ogg"
        : recordedBlob.type.includes("mp4")
            ? "m4a"
            : recordedBlob.type.includes("mpeg")
                ? "mp3"
                : recordedBlob.type.includes("wav")
                    ? "wav"
                    : "webm";

    const formData = new FormData();

    formData.append(
        "file",
        recordedBlob,
        `voice.${extension}`
    );

    sendAudioBtn.disabled = true;

    try {
        showStatus("Uploading and processing audio...");

        const data = await sendToBackend(formData);

        showStatus(JSON.stringify(data, null, 2));

        resetRecording();

    } catch (error) {
        sendAudioBtn.disabled = false;
        showStatus(`Audio processing error: ${error.message}`);
    }
});


// Send text message
sendTextBtn.addEventListener("click", async () => {
    const text = textInput.value.trim();

    if (!text) {
        showStatus("Please enter a text message.");
        return;
    }

    if (isRecording || recordedBlob) {
        showStatus("Please finish or clear the audio recording before sending text.");
        return;
    }

    const formData = new FormData();
    formData.append("input_text", text);

    sendTextBtn.disabled = true;

    try {
        showStatus("Sending text message...");

        const data = await sendToBackend(formData);

        showStatus(JSON.stringify(data, null, 2));
        textInput.value = "";

    } catch (error) {
        showStatus(`Text processing error: ${error.message}`);

    } finally {
        sendTextBtn.disabled = false;
    }
});
