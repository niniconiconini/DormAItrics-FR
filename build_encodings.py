import face_recognition
import os
import pickle
import requests
from config import SERVER_URL, HEADERS, API_KEY

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACES_DIR = os.path.join(BASE_DIR, "faces")
PKL_PATH = os.path.join(BASE_DIR, "encodings.pkl")

known_encodings = []
known_resident_ids = []

for file in os.listdir(FACES_DIR):
    image_path = os.path.join(FACES_DIR, file)
    image = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(image)

    if encodings:
        resident_id = int(os.path.splitext(file)[0].split('_')[0])
        known_encodings.append(encodings[0])
        known_resident_ids.append(resident_id)

with open(PKL_PATH, "wb") as f:
    pickle.dump({
        "known_encodings": known_encodings,
        "known_resident_ids": known_resident_ids
    }, f)

print("Encodings built successfully.")

with open(PKL_PATH, "rb") as f:
    res = requests.post(
        f"{SERVER_URL}/encodings",
        headers=HEADERS,
        data={"api_key": API_KEY},
        files={"encodings": ("encodings.pkl", f, "application/octet-stream")},
        timeout=20
    )
res.raise_for_status()
print("Uploaded encodings.pkl to server.")
