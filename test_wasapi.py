import sounddevice as sd
import soundfile as sf

DEVICE_ID = 8

print("Recording system audio for 10 seconds...")

recording = sd.rec(
    int(10 * 48000),
    samplerate=48000,
    channels=2,
    dtype="float32",
    device=DEVICE_ID
)

sd.wait()

sf.write(
    "system_audio.wav",
    recording,
    48000
)

print("Saved system_audio.wav")