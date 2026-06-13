import os
import queue
import threading
import numpy as np
import sounddevice as sd
import azure.cognitiveservices.speech as speechsdk

from dotenv import load_dotenv

load_dotenv()

DEVICE_ID = 12
SAMPLE_RATE = 48000
CHANNELS = 2

audio_queue = queue.Queue(maxsize=500)

audio_stream = None
speech_recognizer = None


def start_transcription(callback):

    global audio_stream
    global speech_recognizer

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

    speech_recognizer = speechsdk.SpeechRecognizer(
        speech_config=speech_config,
        audio_config=audio_config
    )

    def recognized(evt):

        try:

            if evt.result.text:

                print(
                    f"FINAL: {evt.result.text}"
                )

                callback(
                    evt.result.text
                )

        except Exception as e:

            print(
                f"Recognition callback error: {e}"
            )

    speech_recognizer.recognized.connect(
        recognized
    )

    speech_recognizer.start_continuous_recognition()

    def stream_worker():

        while True:

            try:

                data = audio_queue.get()

                if data is not None:

                    push_stream.write(
                        data
                    )

            except Exception as e:

                print(
                    f"Stream worker error: {e}"
                )

    worker = threading.Thread(
        target=stream_worker,
        daemon=True
    )

    worker.start()

    def audio_callback(
        indata,
        frames,
        time_info,
        status
    ):

        try:

            if status:
                print(status)

            mono = indata.mean(
                axis=1
            )

            mono_int16 = np.clip(
                mono,
                -32768,
                32767
            ).astype(
                np.int16
            )

            audio_queue.put_nowait(
                mono_int16.tobytes()
            )

        except queue.Full:

            pass

        except Exception as e:

            print(
                f"Audio callback error: {e}"
            )

    audio_stream = sd.InputStream(
        device=DEVICE_ID,
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="int16",
        callback=audio_callback
    )

    audio_stream.start()

    print(
        "Stereo Mix streaming started."
    )

    return speech_recognizer