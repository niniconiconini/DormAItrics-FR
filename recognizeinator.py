import face_recognition
import cv2
import os
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACES_DIR = os.path.join(BASE_DIR, "faces")
start_time = time.time()

# Load enrolled image
known_encodings = []
known_resident_ids = []
for file in os.listdir(FACES_DIR):
    image_path = os.path.join(FACES_DIR, file)
    image = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(image)
    if len(encodings) > 0:
        known_encodings.append(encodings[0])
        name = os.path.splitext(file)[0]
        resident_id = int(name.split('_')[0]) 
        known_resident_ids.append(resident_id)

process_this_frame = True
camera = cv2.VideoCapture(0)

cv2.namedWindow(
    "Face Recognition",
    cv2.WINDOW_NORMAL
)

cv2.setWindowProperty(
    "Face Recognition",
    cv2.WND_PROP_TOPMOST,
    1
)

while True:
    success, frame = camera.read()
    if not success:
        break

    small_frame = cv2.resize(
        frame,
        (0, 0),
        fx=0.25,
        fy=0.25
    )

    rgb_small_frame = cv2.cvtColor(
        small_frame,
        cv2.COLOR_BGR2RGB
    )

    if process_this_frame:
        face_locations = face_recognition.face_locations(
            rgb_small_frame
        )

        face_encodings = face_recognition.face_encodings(
            rgb_small_frame,
            face_locations
        )

    process_this_frame = not process_this_frame

    for face_encoding, face_location in zip(
        face_encodings,
        face_locations
    ):

        matches = face_recognition.compare_faces(
        known_encodings,
        face_encoding,
        tolerance=0.45
        )

        matched_resident_id = None

        face_distances = face_recognition.face_distance(
            known_encodings,
            face_encoding
        )
        
        if len(face_distances) > 0:
            best_match_index = face_distances.argmin()
            best_distance = face_distances[best_match_index]
            if matches[best_match_index]:
                matched_resident_id = known_resident_ids[best_match_index]
                print(matched_resident_id)
                camera.release()
                cv2.destroyAllWindows()
                exit()

        top, right, bottom, left = face_location
        top *= 4
        right *= 4
        bottom *= 4
        left *= 4

        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            (0, 255, 0),
            2
        )
        
        # label = f"{matched_resident_id} ({best_distance:.2f})"
        cv2.putText(
            frame,
            # label,
            (left, top - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

    cv2.imshow("Face Recognition", frame)
    cv2.setWindowProperty(
        "Face Recognition",
        cv2.WND_PROP_TOPMOST,
        1
    )

    
    if time.time() - start_time > 10:
        print("0")
        camera.release()
        cv2.destroyAllWindows()
        exit()

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print('0')
        camera.release()
        cv2.destroyAllWindows()
        exit()