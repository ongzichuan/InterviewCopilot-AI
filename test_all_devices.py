import sounddevice as sd

for device in sd.query_devices():
    print(device)