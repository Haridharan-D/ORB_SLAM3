
import cv2
import numpy as np
import glob
import os

# ==========================================
# CAMERA CALIBRATION CONFIGURATION
# ==========================================

CHECKERBOARD = (9, 6)
SQUARE_SIZE = 1.0

IMAGE_DIR = os.path.expanduser(
    "~/robot_slam/calibration/images"
)

OUTPUT_FILE = os.path.expanduser(
    "~/robot_slam/calibration/camera_calibration.yaml"
)

# Corner refinement criteria
criteria = (
    cv2.TERM_CRITERIA_EPS +
    cv2.TERM_CRITERIA_MAX_ITER,
    30,
    0.001
)

# ==========================================
# PREPARE CHECKERBOARD 3D POINTS
# ==========================================

objp = np.zeros(
    (CHECKERBOARD[0] * CHECKERBOARD[1], 3),
    np.float32
)

objp[:, :2] = np.mgrid[
    0:CHECKERBOARD[0],
    0:CHECKERBOARD[1]
].T.reshape(-1, 2)

objp *= SQUARE_SIZE

object_points = []
image_points = []

# ==========================================
# LOAD CALIBRATION IMAGES
# ==========================================

images = sorted(
    glob.glob(
        os.path.join(IMAGE_DIR, "calib_*.jpg")
    )
)

if not images:
    raise SystemExit("ERROR: No calibration images found")

print("======================================")
print("       CAMERA CALIBRATION")
print("======================================")
print("Images found:", len(images))

image_size = None
valid_images = 0

# ==========================================
# DETECT CHECKERBOARD CORNERS
# ==========================================

for filename in images:

    image = cv2.imread(filename)

    if image is None:
        print("Cannot read:", filename)
        continue

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    current_size = (
        gray.shape[1],
        gray.shape[0]
    )

    if image_size is None:
        image_size = current_size

    if current_size != image_size:
        print("Different resolution:", filename)
        continue

    found, corners = cv2.findChessboardCorners(
        gray,
        CHECKERBOARD,
        cv2.CALIB_CB_ADAPTIVE_THRESH |
        cv2.CALIB_CB_NORMALIZE_IMAGE
    )

    if found:

        refined = cv2.cornerSubPix(
            gray,
            corners,
            (11, 11),
            (-1, -1),
            criteria
        )

        object_points.append(objp.copy())
        image_points.append(refined)

        valid_images += 1

        print(
            "Detected:",
            os.path.basename(filename)
        )

    else:

        print(
            "NOT DETECTED:",
            os.path.basename(filename)
        )

print("\nValid images:", valid_images)

if valid_images < 10:
    raise SystemExit(
        "ERROR: Need at least 10 valid images"
    )

# ==========================================
# CALCULATE CAMERA PARAMETERS
# ==========================================

rms, camera_matrix, distortion, rvecs, tvecs = (
    cv2.calibrateCamera(
        object_points,
        image_points,
        image_size,
        None,
        None
    )
)

# ==========================================
# CALCULATE REPROJECTION ERRORS
# ==========================================

errors = []

print("\nIndividual image reprojection errors:")

for i in range(valid_images):

    projected, _ = cv2.projectPoints(
        object_points[i],
        rvecs[i],
        tvecs[i],
        camera_matrix,
        distortion
    )

    # Per-corner 2D RMS error in pixels
    error = cv2.norm(
        image_points[i],
        projected,
        cv2.NORM_L2
    ) / np.sqrt(len(projected))

    errors.append(error)

    print(
        "Image %02d: %.4f pixels"
        % (i + 1, error)
    )

mean_error = float(np.mean(errors))
max_error = float(np.max(errors))
min_error = float(np.min(errors))

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("\n======================================")
print("       CALIBRATION RESULTS")
print("======================================")

print("Image resolution:", image_size)
print("Valid images:", valid_images)

print("\nCamera Matrix:")
print(camera_matrix)

print("\nDistortion Coefficients:")
print(distortion)

print("\nRMS calibration error:", rms)

print("Mean reprojection error:",
      mean_error, "pixels")

print("Minimum reprojection error:",
      min_error, "pixels")

print("Maximum reprojection error:",
      max_error, "pixels")

# ==========================================
# SAVE CALIBRATION YAML
# ==========================================

fs = cv2.FileStorage(
    OUTPUT_FILE,
    cv2.FILE_STORAGE_WRITE
)

fs.write("image_width", image_size[0])
fs.write("image_height", image_size[1])
fs.write("camera_matrix", camera_matrix)
fs.write("distortion_coefficients", distortion)
fs.write("rms_error", float(rms))
fs.write("mean_reprojection_error", mean_error)

fs.release()

print("\nCalibration saved successfully:")
print(OUTPUT_FILE)

print("\n======================================")
print("       CALIBRATION COMPLETE")
print("======================================")
