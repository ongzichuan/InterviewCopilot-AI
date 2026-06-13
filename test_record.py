import soundcard as sc
import soundfile as sf

speaker = sc.default_speaker()

print("Recording system audio for 10 seconds...")

with speaker.recorder(samplerate=48000) as mic:

    data = mic.record(
        numframes=48000 * 10
    )

sf.write(
    "test.wav",
    data,
    48000
)

print("Saved test.wav")