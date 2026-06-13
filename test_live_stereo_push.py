import os
import time
import numpy as np
import sounddevice as sd
import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv

load_dotenv()

DEVICE_ID = 12
SAMPLE_RATE = 48000
CHANNELS = 2

speech_config = speechsdk.SpeechConfig(
    subscription=os.getenv("SPEECH_KEY"),
    region=os.getenv("SPEECH_REGION")
)

speech_config.speech_recognition_language = "en-US"

audio_format = speechsdk.audio.AudioStreamFormat(
    samples_per_second=SAMPLE_RATE,
    bits_per_sample=16,
    channels=1
)

push_stream = speechsdk.audio.PushAudioInputStream(
    stream_format=audio_format
)

audio_config = speechsdk.audio.AudioConfig(
    stream=push_stream
)

recognizer = speechsdk.SpeechRecognizer(
    speech_config=speech_config,
    audio_config=audio_config
)


def recognizing(evt):
    if evt.result.text:
        print("PARTIAL:", evt.result.text)


def recognized(evt):
    if evt.result.text:
        print("FINAL:", evt.result.text)


def audio_callback(indata, frames, time_info, status):
    if status:
        print(status)

    mono = indata.mean(axis=1)

    mono_int16 = np.clip(
        mono,
        -32768,
        32767
    ).astype(np.int16)

    push_stream.write(
        mono_int16.tobytes()
    )


recognizer.recognizing.connect(recognizing)
recognizer.recognized.connect(recognized)

print("Starting live Stereo Mix transcription...")
print("Play YouTube / Teams / Zoom audio now.")
print("Press Ctrl + C to stop.")

recognizer.start_continuous_recognition()

try:
    with sd.InputStream(
        device=DEVICE_ID,
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="int16",
        callback=audio_callback
    ):
        while True:
            time.sleep(0.1)

except KeyboardInterrupt:
    print("Stopping...")

finally:
    recognizer.stop_continuous_recognition()
    push_stream.close()