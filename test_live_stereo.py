import azure.cognitiveservices.speech as speechsdk
import os

from dotenv import load_dotenv

load_dotenv()

speech_config = speechsdk.SpeechConfig(
    subscription=os.getenv("SPEECH_KEY"),
    region=os.getenv("SPEECH_REGION")
)

audio_config = speechsdk.audio.AudioConfig(
    device_name="Stereo Mix (Realtek(R) Audio)"
)

recognizer = speechsdk.SpeechRecognizer(
    speech_config=speech_config,
    audio_config=audio_config
)

print("Listening to Stereo Mix...")

def recognized(evt):

    if evt.result.text:
        print(evt.result.text)

recognizer.recognized.connect(
    recognized
)

recognizer.start_continuous_recognition()

input("Press Enter to stop...\n")

recognizer.stop_continuous_recognition()