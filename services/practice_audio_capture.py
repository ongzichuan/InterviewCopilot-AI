import os
import asyncio
import base64
import json
import time
import math
import threading

import numpy as np
import sounddevice as sd
import websockets
import webrtcvad

from scipy.signal import resample_poly
from dotenv import load_dotenv

load_dotenv()

TARGET_RATE = 24000
MODEL = "gpt-live-transcribe"

URL = (
    "wss://api.openai.com/v1/realtime"
    "?intent=transcription"
)


class PracticeAudioCapture:

    def __init__(self, event_callback):

        self.event_callback = event_callback
        self.stop_event = threading.Event()
        self.worker = None

    def emit(self, event, data=None):

        self.event_callback(event, data)

    def start(self, device_id):

        if self.worker and self.worker.is_alive():
            return False

        self.stop_event.clear()

        self.worker = threading.Thread(
            target=self.capture,
            args=(device_id,),
            daemon=True
        )

        self.worker.start()

        return True

    def stop(self):

        self.stop_event.set()

    def capture(self, device_id):

        try:

            asyncio.run(
                self.live_session(device_id)
            )

        except Exception as e:

            self.emit("error", str(e))

        finally:

            self.emit("stopped")

    async def live_session(self, device_id):

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is missing."
            )

        device = sd.query_devices(
            device_id, "input"
        )

        source_rate = int(
            device["default_samplerate"]
        )

        channels = min(
            2, device["max_input_channels"]
        )

        divisor = math.gcd(
            source_rate, TARGET_RATE
        )

        up = TARGET_RATE // divisor
        down = source_rate // divisor

        loop = asyncio.get_running_loop()

        audio_queue = asyncio.Queue(maxsize=100)

        ready = asyncio.Event()
        pending = 0

        vad = webrtcvad.Vad(2)

        speech_active = False
        speech_frames = 0
        silence_frames = 0
        segment_frames = 0

        vad_buffer = np.empty(
            0, dtype=np.int16
        )

        pcm_buffer = np.empty(
            0, dtype=np.int16
        )

        pre_roll = []
        sent_samples = 0

        def enqueue_audio(audio):

            if not audio_queue.full():

                audio_queue.put_nowait(audio)

            else:

                self.emit(
                    "warning",
                    "Audio buffer full."
                )

        def audio_callback(
            indata, frames, time_info, status
        ):

            if status:
                self.emit("warning", str(status))

            loop.call_soon_threadsafe(
                enqueue_audio,
                indata.copy()
            )

        async with websockets.connect(
            URL,
            additional_headers={
                "Authorization": f"Bearer {api_key}"
            },
            open_timeout=15,
            close_timeout=5
        ) as ws:

            async def receive_events():

                nonlocal pending

                async for message in ws:

                    event = json.loads(message)
                    event_type = event.get("type", "")

                    if event_type == "session.updated":

                        ready.set()

                    elif event_type == (
                        "conversation.item."
                        "input_audio_transcription.delta"
                    ):

                        self.emit(
                            "transcript_delta",
                            {
                                "id": event.get("item_id", ""),
                                "text": event.get("delta", "")
                            }
                        )

                    elif event_type == (
                        "conversation.item."
                        "input_audio_transcription.completed"
                    ):

                        pending = max(0, pending - 1)

                        self.emit(
                            "transcript_completed",
                            {
                                "id": event.get("item_id", ""),
                                "text": event.get("transcript", "")
                            }
                        )

                    elif event_type == (
                        "conversation.item."
                        "input_audio_transcription.failed"
                    ):

                        pending = max(0, pending - 1)

                        self.emit(
                            "warning",
                            "Transcription failed."
                        )

                    elif event_type == "error":

                        raise RuntimeError(
                            str(event.get("error", event))
                        )

            async def send_audio(pcm):

                nonlocal sent_samples

                encoded = base64.b64encode(
                    pcm.astype("<i2").tobytes()
                ).decode("ascii")

                await ws.send(
                    json.dumps({
                        "type": "input_audio_buffer.append",
                        "audio": encoded
                    })
                )

                sent_samples += len(pcm)

            async def commit_audio():

                nonlocal pending, sent_samples

                if sent_samples >= TARGET_RATE // 10:

                    pending += 1

                    await ws.send(
                        json.dumps({
                            "type": "input_audio_buffer.commit"
                        })
                    )

                    sent_samples = 0

                elif sent_samples:

                    await ws.send(
                        json.dumps({
                            "type": "input_audio_buffer.clear"
                        })
                    )

                    sent_samples = 0

            receiver = asyncio.create_task(
                receive_events()
            )

            try:

                await ws.send(
                    json.dumps({
                        "type": "session.update",
                        "session": {
                            "type": "transcription",
                            "audio": {
                                "input": {
                                    "format": {
                                        "type": "audio/pcm",
                                        "rate": TARGET_RATE
                                    },
                                    "transcription": {
                                        "model": MODEL,
                                        "languages": ["en"],
                                        "delay": "low",
                                        "prompt": (
                                            "Network engineering "
                                            "mock interview practice."
                                        ),
                                        "keywords": [
                                            "OSPF",
                                            "BGP",
                                            "VLAN",
                                            "STP",
                                            "DHCP",
                                            "DNS",
                                            "FortiGate",
                                            "Cisco",
                                            "IPv4",
                                            "IPv6",
                                            "Subnetting"
                                        ]
                                    },
                                    "turn_detection": None
                                }
                            }
                        }
                    })
                )

                deadline = time.monotonic() + 15

                while not ready.is_set():

                    if receiver.done():
                        await receiver
                        raise RuntimeError(
                            "Connection closed."
                        )

                    if self.stop_event.is_set():
                        return

                    if time.monotonic() > deadline:
                        raise TimeoutError(
                            "Session configuration timed out."
                        )

                    await asyncio.sleep(0.05)

                if self.stop_event.is_set():
                    return

                started = time.monotonic()

                with sd.InputStream(
                    device=device_id,
                    samplerate=source_rate,
                    channels=channels,
                    dtype="int16",
                    blocksize=int(source_rate * 0.1),
                    callback=audio_callback
                ):

                    self.emit(
                        "started",
                        device["name"]
                    )

                    last_audio = time.monotonic()

                    while not self.stop_event.is_set():

                        if receiver.done():

                            await receiver

                            raise RuntimeError(
                                "Connection closed."
                            )

                        self.emit(
                            "elapsed",
                            int(time.monotonic() - started)
                        )

                        try:

                            audio = await asyncio.wait_for(
                                audio_queue.get(),
                                timeout=0.2
                            )

                        except asyncio.TimeoutError:

                            if time.monotonic() - last_audio > 5:

                                raise RuntimeError(
                                    "No audio frames received."
                                )

                            continue

                        last_audio = time.monotonic()

                        mono = audio.astype(
                            np.float32
                        ).mean(axis=1)

                        rms = float(
                            np.sqrt(np.mean(mono ** 2))
                        )

                        db = 20 * math.log10(
                            max(rms, 1.0) / 32768.0
                        )

                        level = max(
                            0.0,
                            min(1.0, (db + 60) / 60)
                        )

                        self.emit("audio_level", level)

                        if source_rate != TARGET_RATE:

                            mono = resample_poly(
                                mono, up, down
                            )

                        pcm = np.clip(
                            mono, -32768, 32767
                        ).astype("<i2")

                        vad_audio = resample_poly(
                            pcm.astype(np.float32),
                            2, 3
                        )

                        vad_audio = np.clip(
                            vad_audio, -32768, 32767
                        ).astype("<i2")

                        vad_buffer = np.concatenate(
                            (vad_buffer, vad_audio)
                        )

                        pcm_buffer = np.concatenate(
                            (pcm_buffer, pcm)
                        )

                        while (
                            len(vad_buffer) >= 320
                            and len(pcm_buffer) >= 480
                        ):

                            vad_frame = vad_buffer[:320]
                            vad_buffer = vad_buffer[320:]

                            pcm_frame = pcm_buffer[:480]
                            pcm_buffer = pcm_buffer[480:]

                            detected = vad.is_speech(
                                vad_frame.tobytes(),
                                16000
                            )

                            if not speech_active:

                                pre_roll.append(pcm_frame)

                                if len(pre_roll) > 25:
                                    pre_roll.pop(0)

                                if detected:
                                    speech_frames += 1
                                else:
                                    speech_frames = 0

                                if speech_frames >= 10:

                                    speech_active = True
                                    silence_frames = 0
                                    segment_frames = 0

                                    self.emit(
                                        "speech_started"
                                    )

                                    await send_audio(
                                        np.concatenate(pre_roll)
                                    )

                                    pre_roll.clear()

                            else:

                                await send_audio(pcm_frame)

                                segment_frames += 1

                                if detected:
                                    silence_frames = 0
                                else:
                                    silence_frames += 1

                                if (
                                    silence_frames >= 40
                                    or segment_frames >= 1500
                                ):

                                    await commit_audio()

                                    speech_active = False
                                    speech_frames = 0
                                    silence_frames = 0
                                    segment_frames = 0

                                    self.emit(
                                        "speech_ended"
                                    )

                if sent_samples:

                    await commit_audio()

                deadline = time.monotonic() + 20

                while pending > 0:

                    if receiver.done():
                        await receiver
                        raise RuntimeError(
                            "Connection closed."
                        )

                    if time.monotonic() > deadline:

                        self.emit(
                            "warning",
                            "Final transcript timed out."
                        )

                        break

                    await asyncio.sleep(0.1)

            finally:

                receiver.cancel()

                await asyncio.gather(
                    receiver,
                    return_exceptions=True
                )
