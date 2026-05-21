import cv2
import os
import face_recognition
import numpy as np
import uuid
import csv

# Adjust paths as needed
BASE_DIR = r"c:/Personal Workspace/SmartAttendance"
IMAGES_PATH = os.path.join(BASE_DIR, "images")
ENCODINGS_PATH = os.path.join(BASE_DIR, "encodings")
USER_ID_FILE = os.path.join(BASE_DIR, "user_ids.csv")

os.makedirs(IMAGES_PATH, exist_ok=True)
os.makedirs(ENCODINGS_PATH, exist_ok=True)

def create_user_folders(name):
    user_image_dir = os.path.join(IMAGES_PATH, name)
    user_encoding_dir = os.path.join(ENCODINGS_PATH, name)
    os.makedirs(user_image_dir, exist_ok=True)
    os.makedirs(user_encoding_dir, exist_ok=True)
    return user_image_dir, user_encoding_dir

def save_user_id(name, user_id):
    if not os.path.exists(USER_ID_FILE):
        with open(USER_ID_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "ID"])

    with open(USER_ID_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([name, user_id])

def register_user(name, user_id, num_images=15):
    image_dir, enc_dir = create_user_folders(name)
    cap = cv2.VideoCapture(0)

    print(f"[INFO] Starting webcam for '{name}'. Press 'q' to quit.")
    count = 0

    while count < num_images:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to capture from webcam.")
            break

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame)

        for face_location in face_locations:
            top, right, bottom, left = face_location
            face_image = rgb_frame[top:bottom, left:right]
            face_image = cv2.resize(face_image, (150, 150))

            encodings = face_recognition.face_encodings(face_image)
            if encodings:
                encoding = encodings[0]

                # Save encoding
                enc_filename = f"{name}_{uuid.uuid4().hex[:6]}.npy"
                np.save(os.path.join(enc_dir, enc_filename), encoding)

                # Optionally save cropped face image
                img_filename = f"{name}_{uuid.uuid4().hex[:6]}.jpg"
                cv2.imwrite(os.path.join(image_dir, img_filename), cv2.cvtColor(face_image, cv2.COLOR_RGB2BGR))

                print(f"[OK] Saved: {enc_filename}")
                count += 1

        # Draw detected face rectangles on the webcam feed
        for face_location in face_locations:
            top, right, bottom, left = face_location
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

        cv2.imshow("Face Registration", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("[INFO] Registration aborted.")
            break

    cap.release()
    cv2.destroyAllWindows()
    print(f"[DONE] {count} encodings saved for '{name}'.")

if __name__ == "__main__":
    name = input("Enter your full name: ").strip()
    user_id = input("Enter your 10-digit ID: ").strip()

    if len(user_id) != 10 or not user_id.isdigit():
        print("[ERROR] ID must be exactly 10 digits.")
    elif not name:
        print("[ERROR] Name cannot be empty.")
    else:
        save_user_id(name, user_id)
        register_user(name, user_id)
