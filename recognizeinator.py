import face_recognition
import cv2
import os
import time
import pickle
import sys
import requests
from datetime import datetime
from config import SERVER_URL, HEADERS
from config import SERVER_URL, HEADERS, API_KEY

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PKL_PATH = os.path.join(BASE_DIR, "encodings.pkl")

# 1. Sync latest encodings.pkl from server
try:
    res = requests.get(f"{SERVER_URL}/encodings", headers=HEADERS, params={"api_key": API_KEY}, timeout=15)
    if res.status_code == 200:
        with open(PKL_PATH, "wb") as f:
            f.write(res.content)
except Exception:
    pass  # Fallback to local encodings.pkl if offline momentarily

if not os.path.exists(PKL_PATH):
    print("0")
    sys.exit()

start_time = time.time()

with open(PKL_PATH, "rb") as f:
    data = pickle.load(f)

known_encodings = data["known_encodings"]
known_resident_ids = data["known_resident_ids"]

process_this_frame = True
face_locations = []
face_encodings = []
camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

cv2.namedWindow("Face Recognition", cv2.WINDOW_NORMAL)
cv2.setWindowProperty("Face Recognition", cv2.WND_PROP_TOPMOST, 1)

while True:
    success, frame = camera.read()
    if not success:
        break
    frame = cv2.flip(frame, 1)

    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    if process_this_frame:
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

    process_this_frame = not process_this_frame

    for face_encoding, face_location in zip(face_encodings, face_locations):
        matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.45)
        matched_resident_id = None
        face_distances = face_recognition.face_distance(known_encodings, face_encoding)

        if len(face_distances) > 0:
            best_match_index = face_distances.argmin()
            if matches[best_match_index]:
                matched_resident_id = known_resident_ids[best_match_index]

                proof_dir = os.path.join(BASE_DIR, "proof")
                os.makedirs(proof_dir, exist_ok=True)
                timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                proof_filename = f"proof_{matched_resident_id}_{timestamp}.jpg"
                local_proof_path = os.path.join(proof_dir, proof_filename)
                cv2.imwrite(local_proof_path, frame)

                # Upload proof photo to Laravel server
                with open(local_proof_path, "rb") as img_file:
                    upload_res = requests.post(
                        f"{SERVER_URL}/proof",
                        headers=HEADERS,
                        data={"filename": proof_filename, "api_key": API_KEY},
                        files={"proof": (proof_filename, img_file, "image/jpeg")},
                        timeout=15
                    )
                upload_res.raise_for_status()
                server_proof_path = upload_res.json()["proof_path"]


                if os.path.exists(local_proof_path):
                    os.remove(local_proof_path)

                print(f"{matched_resident_id}|{server_proof_path}")
                camera.release()
                cv2.destroyAllWindows()
                cv2.waitKey(1)
                sys.exit()

        top, right, bottom, left = [v * 4 for v in face_location]
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

    cv2.imshow("Face Recognition", frame)

    if time.time() - start_time > 10 or (cv2.waitKey(1) & 0xFF == 27):
        print("0")
        camera.release()
        cv2.destroyAllWindows()
        cv2.waitKey(1)
        sys.exit()