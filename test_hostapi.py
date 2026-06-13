import sounddevice as sd

for hostapi in sd.query_hostapis():
    print(hostapi)