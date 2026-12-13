
import cv2
import os

SAVE_DIR = os.path.expanduser(
    "~/robot_slam/calibration/images"
)

os.makedirs(SAVE_DIR, exist_ok=True)

CHECKERBOARD = (9, 6)

cap = cv2.VideoCapture(0, cv2.CAP_V4L2)

cap.set(cv2.CAP_PROP_FOURCC,
        cv2.VideoWriter_fourcc(*'MJPG'))
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

if not cap.isOpened():
    raise SystemExit("ERROR: Cannot open webcam")

count = 0

print("\nCamera ready.")
print("Adjust the checkerboard orientation for each image.")
print("Press ENTER to capture.")
print("Type q and press ENTER to finish.\n")

while True:

    command = input(
        "Position %02d - ENTER to capture / q to quit: "
        % (count + 1)
    )

    if command.lower() == 'q':
        break

    # Discard old buffered frames
    for _ in range(5):
        cap.read()

    ret, frame = cap.read()

    if not ret:
        print("ERROR: Frame capture failed")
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
        print("Checkerboard not detected.")
        print("Adjust position, focus or lighting.")
        continue

    criteria = (
        cv2.TERM_CRITERIA_EPS +
        cv2.TERM_CRITERIA_MAX_ITER,
        30,
        0.001
    )

    corners = cv2.cornerSubPix(
        gray,
        corners,
        (11, 11),
        (-1, -1),
        criteria
    )

    count += 1

    filename = os.path.join(
        SAVE_DIR,
        "calib_%02d.jpg" % count
    )

    cv2.imwrite(filename, frame)

    print("Saved:", filename)
    print("Images collected:", count)

cap.release()

print("\nCalibration image collection finished.")
print("Total images:", count)
print("Saved in:", SAVE_DIR)
