import cv2
import face_recognition
import numpy as np

def sanitize_frame_for_recognition(frame):
    # Re-encode frame to JPEG and decode it again to ensure it's a proper 8-bit RGB.
    ret, buf = cv2.imencode('.jpg', frame)
    if not ret:
        return None
    img = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return rgb_img

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("[ERROR] Webcam could not be opened.")
    exit()

print("[INFO] Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Failed to grab frame.")
        break

    # Sanitize the frame for face_recognition.
    rgb_frame = sanitize_frame_for_recognition(frame)
    if rgb_frame is None:
        print("[ERROR] Frame format invalid after re-encoding.")
        break

    # Resize for performance
    small_rgb = cv2.resize(rgb_frame, (0, 0), fx=0.25, fy=0.25)

    # Facial detection.
    face_locations = face_recognition.face_locations(small_rgb)
    face_encodings = face_recognition.face_encodings(small_rgb, face_locations)

    for (top, right, bottom, left) in face_locations:
        # Scale back up
        top *= 4
        right *= 4
        bottom *= 4
        left *= 4

        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.putText(frame, "Face OK", (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    if not face_encodings:
        cv2.putText(frame, "❌ No encodable face", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

    cv2.imshow("Webcam Face Encoding Test", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("[INFO] Exiting test.")
        break

cap.release()
cv2.destroyAllWindows()
