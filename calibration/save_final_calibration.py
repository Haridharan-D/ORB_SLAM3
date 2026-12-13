
import cv2
import numpy as np
import os

OUTPUT = os.path.expanduser(
    "~/robot_slam/calibration/camera_calibration_final.yaml"
)

camera_matrix = np.array([
    [477.3595562276694, 0.0, 336.4053655254396],
    [0.0, 477.03024991550876, 229.9528156183714],
    [0.0, 0.0, 1.0]
], dtype=np.float64)

distortion = np.array([
    [0.00339058, -0.08264889,
     0.00035751, -0.00151147, 0.05382116]
], dtype=np.float64)

fs = cv2.FileStorage(
    OUTPUT,
    cv2.FILE_STORAGE_WRITE
)

fs.write("image_width", 640)
fs.write("image_height", 480)
fs.write("camera_matrix", camera_matrix)
fs.write("distortion_coefficients", distortion)
fs.write("rms_error", 0.5035382573584212)
fs.write("mean_reprojection_error", 0.3776987975002837)

fs.release()

print("Final calibration saved:")
print(OUTPUT)

# Verify the saved file
check = cv2.FileStorage(
    OUTPUT,
    cv2.FILE_STORAGE_READ
)

print("\nVerified camera matrix:")
print(check.getNode("camera_matrix").mat())

print("\nVerified distortion:")
print(check.getNode("distortion_coefficients").mat())

check.release()
