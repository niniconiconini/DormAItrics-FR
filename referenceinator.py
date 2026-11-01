import cv2
import os

resident_name = input("Enter resident's name: ")
capture_count = 0

# Face detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

camera = cv2.VideoCapture(0)

while True:
    success, frame = camera.read()

    if not success:
        break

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
    
    # save me
    cv2.putText(
        frame,
        f"Press spacebar to save face reference",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow("Face Enrollment", frame)

    key = cv2.waitKey(1)

    if key == ord(' '):
        capture_count += 1
        filename = f"faces/{resident_name}_{capture_count}.jpg"
        cv2.imwrite(filename, frame)
        print(f"Saved: {filename}")

    if capture_count == 5:
        print("Enrollment Complete!")
        break

camera.release()
cv2.destroyAllWindows()