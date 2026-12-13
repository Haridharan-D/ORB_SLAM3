
import cv2
import numpy as np
import glob
import os

CHECKERBOARD = (9, 6)
SQUARE_SIZE = 1.0

IMAGE_DIR = os.path.expanduser(
    "~/robot_slam/calibration/images"
)

EXCLUDED = {
    "calib_11.jpg",
    "calib_12.jpg",
    "calib_13.jpg"
}

criteria = (
    cv2.TERM_CRITERIA_EPS +
    cv2.TERM_CRITERIA_MAX_ITER,
    30,
    0.001
)

objp = np.zeros(
    (CHECKERBOARD[0] * CHECKERBOARD[1], 3),
    np.float32
)

objp[:, :2] = np.mgrid[
    0:CHECKERBOARD[0],
    0:CHECKERBOARD[1]
].T.reshape(-1, 2)

objp *= SQUARE_SIZE


def calibrate_dataset(files, label):

    object_points = []
    image_points = []
    filenames = []
    image_size = None

    print("\n" + "=" * 55)
    print(label)
    print("=" * 55)

    for filename in files:

        image = cv2.imread(filename)

        if image is None:
            print("Cannot read:", filename)
            continue

        gray = cv2.cvtColor(
            image, cv2.COLOR_BGR2GRAY
        )

        current_size = (
            gray.shape[1],
            gray.shape[0]
        )

        if image_size is None:
            image_size = current_size

        if current_size != image_size:
            print("Resolution mismatch:", filename)
            continue

        found, corners = cv2.findChessboardCorners(
            gray,
            CHECKERBOARD,
            cv2.CALIB_CB_ADAPTIVE_THRESH |
            cv2.CALIB_CB_NORMALIZE_IMAGE
        )

        if not found:
            print("Not detected:", os.path.basename(filename))
            continue

        refined = cv2.cornerSubPix(
            gray,
            corners,
            (11, 11),
            (-1, -1),
            criteria
        )

        object_points.append(objp.copy())
        image_points.append(refined)
        filenames.append(os.path.basename(filename))

    if len(object_points) < 10:
        raise RuntimeError("Not enough valid images")

    rms, K, dist, rvecs, tvecs = cv2.calibrateCamera(
        object_points,
        image_points,
        image_size,
        None,
        None
    )

    errors = []

    print("\nValid images:", len(filenames))
    print("\nIndividual reprojection errors:")

    for i, filename in enumerate(filenames):

        projected, _ = cv2.projectPoints(
            object_points[i],
            rvecs[i],
            tvecs[i],
            K,
            dist
        )

        error = cv2.norm(
            image_points[i],
            projected,
            cv2.NORM_L2
        ) / np.sqrt(len(projected))

        errors.append(error)

        print(f"{filename}: {error:.4f} pixels")

    print("\nCamera matrix:")
    print(K)

    print("\nDistortion coefficients:")
    print(dist)

    print("\nRMS error:", rms)
    print("Mean reprojection error:",
          np.mean(errors), "pixels")
    print("Minimum error:", np.min(errors), "pixels")
    print("Maximum error:", np.max(errors), "pixels")

    return {
        "K": K,
        "dist": dist,
        "rms": rms,
        "mean": float(np.mean(errors)),
        "count": len(filenames)
    }


all_files = sorted(
    glob.glob(os.path.join(IMAGE_DIR, "calib_*.jpg"))
)

if not all_files:
    raise SystemExit("No calibration images found")

filtered_files = [
    f for f in all_files
    if os.path.basename(f) not in EXCLUDED
]

print("Total images found:", len(all_files))
print("Excluded images:", sorted(EXCLUDED))
print("Images in filtered dataset:", len(filtered_files))

result_A = calibrate_dataset(
    all_files,
    "TEST A - ALL IMAGES"
)

result_B = calibrate_dataset(
    filtered_files,
    "TEST B - WITHOUT IMAGES 11, 12, 13"
)

print("\n" + "=" * 55)
print("FINAL COMPARISON")
print("=" * 55)

for name, result in [
    ("TEST A - 53 images", result_A),
    ("TEST B - filtered images", result_B)
]:

    print("\n", name)
    print("Image count:", result["count"])
    print("fx:", result["K"][0, 0])
    print("fy:", result["K"][1, 1])
    print("cx:", result["K"][0, 2])
    print("cy:", result["K"][1, 2])
    print("RMS:", result["rms"])
    print("Mean error:", result["mean"])

print("\nComparison completed.")
print("Original calibration YAML was not modified.")
