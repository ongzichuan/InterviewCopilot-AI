import os
import io
import time
import wave
import math
import threading

import numpy as np
import sounddevice as sd

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    timeout=30.0,
    max_retries=1
)

DEVICE_ID = int(
    os.getenv("AUDIO_DEVICE_ID", "1")
)

MODEL = os.getenv(
    "OPENAI_TRANSCRIPTION_MODEL",
    "gpt-transcribe"
)

MIN_AUDIO_PEAK = 100
MIN_AUDIO_RMS = 15


def get_audio_devices(mme_only=True):

    devices = sd.query_devices()
    hostapis = sd.query_hostapis()

    results = []

    for index, device in enumerate(devices):

        if device["max_input_channels"] <= 0:
            continue

        hostapi = hostapis[device["hostapi"]]["name"]

        if mme_only and os.name == "nt":
            if hostapi.upper() != "MME":
                continue

        name = device["name"]

        if "sound mapper" in name.lower():
            continue

        results.append({
            "id": index,
            "name": name,
            "hostapi": hostapi,
            "channels": device["max_input_channels"],
            "sample_rate": int(
                device["default_samplerate"]
            ),
            "label": f"[{index}] {name} ({hostapi})"
        })

    return results


def get_default_audio_device(devices):

    for device in devices:
        if device["id"] == DEVICE_ID:
            return device

    for device in devices:
        if "microphone" in device["name"].lower():
            return device

    return devices[0] if devices else None


def emit_event(callback, event, data=None):

    if callback is not None:
        callback(event, data)


def calculate_audio_level(rms):

    if rms <= 0:
        return 0.0

    dbfs = 20 * math.log10(
        max(rms, 1.0) / 32768.0
    )

    level = (dbfs + 60.0) / 60.0

    return max(0.0, min(1.0, level))


def record_audio(
    seconds=10,
    device_id=None,
    event_callback=None
):

    if seconds <= 0 or seconds > 60:
        raise ValueError(
            "Recording duration must be between 1 and 60 seconds."
        )

    selected_device = (
        DEVICE_ID
        if device_id is None
        else int(device_id)
    )

    device_info = sd.query_devices(
        selected_device,
        "input"
    )

    sample_rate = int(
        device_info["default_samplerate"]
    )

    channels = min(
        2,
        device_info["max_input_channels"]
    )

    audio_chunks = []
    callback_errors = []

    lock = threading.Lock()

    latest_rms = 0.0
    latest_peak = 0

    print(
        f"Audio device ID: {selected_device}",
        flush=True
    )

    print(
        f"Audio device: {device_info['name']}",
        flush=True
    )

    print(
        f"Sample rate: {sample_rate}",
        flush=True
    )

    print(
        f"Channels: {channels}",
        flush=True
    )

    def audio_callback(
        indata,
        frames,
        time_info,
        status
    ):

        nonlocal latest_rms
        nonlocal latest_peak

        if status:
            print(
                f"Audio status: {status}",
                flush=True
            )

        try:

            copied = indata.copy()

            samples = copied.astype(np.float32)

            rms = float(
                np.sqrt(
                    np.mean(samples ** 2)
                )
            )

            peak = int(
                np.max(np.abs(samples))
            )

            with lock:

                audio_chunks.append(copied)

                latest_rms = rms
                latest_peak = peak

        except Exception as e:

            callback_errors.append(str(e))

    emit_event(
        event_callback,
        "audio_phase",
        "Opening audio device..."
    )

    stream = sd.InputStream(
        device=selected_device,
        samplerate=sample_rate,
        channels=channels,
        dtype="int16",
        callback=audio_callback,
        blocksize=0
    )

    try:

        stream.start()

        print(
            "Audio stream started.",
            flush=True
        )

        emit_event(
            event_callback,
            "audio_phase",
            "Recording"
        )

        start_time = time.monotonic()
        deadline = start_time + seconds

        last_remaining = None

        while time.monotonic() < deadline:

            now = time.monotonic()

            remaining = max(
                0,
                math.ceil(deadline - now)
            )

            elapsed = now - start_time

            progress = min(
                1.0,
                elapsed / seconds
            )

            with lock:

                rms = latest_rms
                peak = latest_peak

            level = calculate_audio_level(rms)

            emit_event(
                event_callback,
                "audio_progress",
                {
                    "remaining": remaining,
                    "progress": progress,
                    "level": level,
                    "rms": rms,
                    "peak": peak
                }
            )

            if remaining != last_remaining:

                print(
                    f"Recording... {remaining}s remaining",
                    flush=True
                )

                last_remaining = remaining

            time.sleep(0.1)

    finally:

        try:
            stream.abort()
        finally:
            stream.close()

    emit_event(
        event_callback,
        "audio_progress",
        {
            "remaining": 0,
            "progress": 1.0,
            "level": 0.0,
            "rms": 0.0,
            "peak": 0
        }
    )

    print(
        "Recording completed.",
        flush=True
    )

    if callback_errors:
        raise RuntimeError(callback_errors[0])

    if not audio_chunks:
        raise RuntimeError(
            "No audio frames were captured."
        )

    audio = np.concatenate(
        audio_chunks,
        axis=0
    )

    mono = audio.astype(
        np.float32
    ).mean(axis=1)

    mono = np.clip(
        mono,
        -32768,
        32767
    ).astype(np.int16)

    peak = int(
        np.max(
            np.abs(
                mono.astype(np.int32)
            )
        )
    )

    rms = float(
        np.sqrt(
            np.mean(
                mono.astype(np.float64) ** 2
            )
        )
    )

    print(
        f"Audio peak: {peak}",
        flush=True
    )

    print(
        f"Audio RMS: {rms:.2f}",
        flush=True
    )

    if (
        peak < MIN_AUDIO_PEAK
        or rms < MIN_AUDIO_RMS
    ):

        raise RuntimeError(
            "No usable audio detected. "
            "Check the selected audio source "
            "and recording volume."
        )

    return mono, sample_rate


def create_wav(audio, sample_rate):

    audio_file = io.BytesIO()

    with wave.open(audio_file, "wb") as wav_file:

        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)

        wav_file.writeframes(
            audio.tobytes()
        )

    audio_file.seek(0)
    audio_file.name = "practice_audio.wav"

    return audio_file


def transcribe_audio(
    audio,
    sample_rate,
    event_callback=None
):

    if audio.size == 0:
        return ""

    emit_event(
        event_callback,
        "audio_phase",
        "Transcribing"
    )

    audio_file = create_wav(
        audio,
        sample_rate
    )

    print(
        "Sending audio to OpenAI...",
        flush=True
    )

    start_time = time.perf_counter()

    try:

        response = client.audio.transcriptions.create(
            model=MODEL,
            file=audio_file
        )

        text = (response.text or "").strip()

        elapsed = (
            time.perf_counter() - start_time
        )

        print(
            f"Transcription time: {elapsed:.2f} seconds",
            flush=True
        )

        print(
            f"Transcript: {text}",
            flush=True
        )

        emit_event(
            event_callback,
            "transcription_time",
            elapsed
        )

        return text

    finally:

        audio_file.close()


def record_and_transcribe(
    seconds=10,
    device_id=None,
    event_callback=None
):

    audio, sample_rate = record_audio(
        seconds,
        device_id,
        event_callback
    )

    return transcribe_audio(
        audio,
        sample_rate,
        event_callback
    )