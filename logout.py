import os
import pandas as pd
from datetime import datetime, timedelta

BASE_DIR = r"c:/Personal Workspace/SmartAttendance"
ATTENDANCE_DIR = os.path.join(BASE_DIR, "attendance")
MANUAL_FILE = os.path.join(BASE_DIR, "manual_logout.txt")

now = datetime.now()
date_str = now.strftime("%Y-%m-%d")
month_file = os.path.join(ATTENDANCE_DIR, f"attendance_{now.year}_{now.month:02}.csv")

if not os.path.exists(month_file):
    print(f"[ERROR] Attendance file not found for {date_str}")
    exit()

attendance_df = pd.read_csv(month_file)

# Filter daily records
today_mask = attendance_df["Date"] == date_str
today_df = attendance_df[today_mask].copy()

if today_df.empty:
    print(f"[INFO] No attendance records for {date_str}")
    exit()

# ✅ Read manual logout entries
manual_entries = []
if os.path.exists(MANUAL_FILE):
    with open(MANUAL_FILE) as f:
        manual_entries = [line.strip() for line in f.readlines() if line.strip()]
    os.remove(MANUAL_FILE)

# Manual logout logic
for entry in manual_entries:
    match_idx = today_df[
        (today_df["Name"] == entry) | (today_df["ID"].astype(str) == entry)
    ].index

    if not match_idx.empty:
        logout_time = datetime.now().strftime("%H:%M:%S")
        today_df.loc[match_idx, "Time (Logout)"] = logout_time
        print(f"[MANUAL LOGOUT] {entry} at {logout_time}")
    else:
        print(f"[NOT FOUND] No record for: {entry}")

# ✅ Auto logout logic
for idx, row in today_df.iterrows():
    if pd.notna(row["Time (Logout)"]) and str(row["Time (Logout)"]).strip() != "":
        continue

    try:
        login_dt = datetime.strptime(f"{row['Date']} {row['Time (Log In)']}", "%Y-%m-%d %H:%M:%S")
        auto_logout_time = login_dt + timedelta(hours=2)
        logout_str = min(auto_logout_time, datetime.now()).strftime("%H:%M:%S")
        today_df.at[idx, "Time (Logout)"] = logout_str
        print(f"[AUTO LOGOUT] {row['Name']} at {logout_str}")
    except Exception as e:
        print(f"[ERROR] parsing login time for {row['Name']}: {e}")

# Save updated file
attendance_df.update(today_df)
attendance_df.to_csv(month_file, index=False)
print(f"[DONE] Logout times updated → {month_file}")
