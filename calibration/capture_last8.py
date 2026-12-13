
import cv2
import os

SAVE_DIR = os.path.expanduser(
    "~/robot_slam/calibration/images"
)

TARGET = 53
count = len([
    f for f in os.listdir(SAVE_DIR)
    if f.startswith("calib_") and f.endswith(".jpg")
])

cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
cap.set(cv2.CAP_PROP_FOURCC,
        cv2.VideoWriter_fourcc(*"MJPG"))
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    raise SystemExit("Camera connection failed")

print(f"Existing images: {count}")
print(f"Capture {TARGET - count} additional images")

while count < TARGET:
    command = input(
        f"Image {count + 1}/{TARGET}: ENTER to capture, q to quit: "
    )

    if command.lower() == "q":
        break

    for _ in range(5):
        cap.read()

    ret, frame = cap.read()

    if not ret:
        print("Camera frame failed")
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    found, corners = cv2.findChessboardCorners(
        gray, (9, 6),
        cv2.CALIB_CB_ADAPTIVE_THRESH |
        cv2.CALIB_CB_NORMALIZE_IMAGE
    )

    if not found:
        print("Checkerboard not detected. Try again.")
        continue

    count += 1
    filename = os.path.join(
        SAVE_DIR, f"calib_{count:02d}.jpg"
    )

    cv2.imwrite(filename, frame)
    print("Saved:", filename)

cap.release()
print("Final image count:", count)
