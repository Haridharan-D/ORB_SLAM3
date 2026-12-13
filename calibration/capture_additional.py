
import cv2
import os
import glob

SAVE_DIR = os.path.expanduser(
    "~/robot_slam/calibration/images"
)

CHECKERBOARD = (9, 6)

existing = glob.glob(
    os.path.join(SAVE_DIR, "calib_*.jpg")
)

count = len(existing)

cap = cv2.VideoCapture(0, cv2.CAP_V4L2)

cap.set(cv2.CAP_PROP_FOURCC,
        cv2.VideoWriter_fourcc(*"MJPG"))
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

if not cap.isOpened():
    raise SystemExit("Camera connection failed")

print("Existing images:", count)
print("Starting from image:", count + 1)
print("Target total: 45")
print("Press ENTER to capture.")
print("Type q to quit.")

while count < 45:

    command = input(
        f"Image {count + 1}/45 - ENTER or q: "
    )

    if command.lower() == "q":
        break

    for _ in range(5):
        cap.read()

    ret, frame = cap.read()

    if not ret:
        print("Frame capture failed")
        continue

    gray = cv2.cvtColor(
        frame, cv2.COLOR_BGR2GRAY
    )

    found, corners = cv2.findChessboardCorners(
        gray,
        CHECKERBOARD,
        cv2.CALIB_CB_ADAPTIVE_THRESH |
        cv2.CALIB_CB_NORMALIZE_IMAGE
    )

    if not found:
        print("Checkerboard not detected. Retry.")
        continue

    filename = os.path.join(
        SAVE_DIR,
        f"calib_{count + 1:02d}.jpg"
    )

    cv2.imwrite(filename, frame)

    count += 1

    print("Saved:", filename)

cap.release()

print("\nTotal images:", count)
print("Capture session completed.")
