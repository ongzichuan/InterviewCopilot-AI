import soundcard as sc

print("Testing...")

for speaker in sc.all_speakers():
    print(speaker.name)

input("Press Enter to exit...")