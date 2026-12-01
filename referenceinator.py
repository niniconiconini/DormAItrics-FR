import cv2
import os
import sys
import time

resident_id = sys.argv[1]
capture_count = 0
capture_instructions = [
    "Look Straight",
    "Turn Left",
    "Turn Right",
    "Look Up",
    "Look Down"
]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACES_DIR = os.path.join(BASE_DIR, "faces")

# Face detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

cv2.namedWindow(
    "Face Enrollment",
    cv2.WINDOW_NORMAL
)

cv2.setWindowProperty(
    "Face Enrollment",
    cv2.WND_PROP_TOPMOST,
    1
)

while True:
    success, frame = camera.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    for (x, y, w, h) in faces:
        cv2.rectangle(
            frame,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

    cv2.putText(
        frame,
        "Press SPACE to capture / ESC to exit",
        (10, 110),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )
    
    # save me
    instruction = capture_instructions[capture_count]
    cv2.putText(
        frame,
        f"Photo {capture_count + 1}/5",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.putText(
        frame,
        instruction,
        (10, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow("Face Enrollment", frame)
    cv2.setWindowProperty(
        "Face Enrollment",
        cv2.WND_PROP_TOPMOST,
        1
    )

    key = cv2.waitKey(1) & 0xFF
    if key == 27: # esc is pressed
        print('CANCELLED')
        break

    if key == ord(' '):
        capture_count += 1
        filename = os.path.join(FACES_DIR, f"{resident_id}_{capture_count}.jpg")
        cv2.imwrite(filename, frame)
        print(f"Saved: {filename}")

    if capture_count == 5:
        print("Enrollment Complete!")
        break

camera.release()
cv2.destroyAllWindows()