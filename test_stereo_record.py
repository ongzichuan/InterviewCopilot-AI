import sounddevice as sd
import soundfile as sf

DEVICE_ID = 12

print(sd.query_devices(DEVICE_ID))

print("Recording 10 seconds...")

recording = sd.rec(
    int(10 * 48000),
    samplerate=48000,
    channels=2,
    device=DEVICE_ID,
    dtype="float32"
)

sd.wait()

sf.write(
    "stereo_test.wav",
    recording,
    48000
)

print("Saved stereo_test.wav")