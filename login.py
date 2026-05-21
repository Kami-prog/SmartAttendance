import cv2
import face_recognition
import os
import numpy as np
import pandas as pd
from datetime import datetime

BASE_DIR = r"c:/Personal Workspace/SmartAttendance"
ENCODINGS_PATH = os.path.join(BASE_DIR, "encodings")
USER_ID_FILE = os.path.join(BASE_DIR, "user_ids.csv")
ATTENDANCE_DIR = os.path.join(BASE_DIR, "attendance")
os.makedirs(ATTENDANCE_DIR, exist_ok=True)

# Load Name-ID mapping
def load_user_ids():
    if not os.path.exists(USER_ID_FILE):
        return {}
    df = pd.read_csv(USER_ID_FILE)
    return dict(zip(df["Name"], df["ID"]))

user_ids = load_user_ids()

# Load known encodings
known_encodings = []
known_names = []

for person in os.listdir(ENCODINGS_PATH):
    person_dir = os.path.join(ENCODINGS_PATH, person)
    if not os.path.isdir(person_dir):
        continue
    for enc_file in os.listdir(person_dir):
        if enc_file.endswith(".npy"):
            encoding = np.load(os.path.join(person_dir, enc_file))
            known_encodings.append(encoding)
            known_names.append(person)

print(f"[INFO] Loaded {len(known_encodings)} face encodings.")

# Attendance file
now = datetime.now()
date_str = now.strftime("%Y-%m-%d")
attendance_file = os.path.join(ATTENDANCE_DIR, f"attendance_{now.year}_{now.month:02}.csv")

columns = ["Name", "ID", "Date", "Time (Log In)", "Time (Logout)"]
if os.path.exists(attendance_file):
    attendance_df = pd.read_csv(attendance_file)
else:
    attendance_df = pd.DataFrame(columns=columns)

# Webcam loop
cap = cv2.VideoCapture(0)
frame_count = 0
face_locations = []
face_names = []

print("[INFO] Press 'q' to stop login camera.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1

    # Resize frame for faster processing
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    if frame_count % 5 == 0:
        # Update face locations & encodings every 5th frame
        face_locations = face_recognition.face_locations(rgb_small)
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

        face_names = []
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
            face_distances = face_recognition.face_distance(known_encodings, face_encoding)

            name = "Unknown"
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = known_names[best_match_index]

            face_names.append(name)

            # Save attendance if matched
            if name != "Unknown":
                user_id = user_ids.get(name, "N/A")
                existing = attendance_df[
                    (attendance_df["Name"] == name) &
                    (attendance_df["Date"] == date_str)
                ]
                if existing.empty:
                    now = datetime.now()
                    new_row = {
                        "Name": name,
                        "ID": user_id,
                        "Date": date_str,
                        "Time (Log In)": now.strftime("%H:%M:%S"),
                        "Time (Logout)": ""
                    }
                    attendance_df = pd.concat([attendance_df, pd.DataFrame([new_row])], ignore_index=True)
                    print(f"[LOGGED IN] {name} ({user_id}) at {new_row['Time (Log In)']}")

    # Always draw boxes and names using the last detection
    for (top, right, bottom, left), name in zip(face_locations, face_names):
        top *= 4
        right *= 4
        bottom *= 4
        left *= 4

        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

    cv2.imshow("Login Camera", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
attendance_df.to_csv(attendance_file, index=False)
print(f"[SAVED] Attendance log updated → {attendance_file}")
