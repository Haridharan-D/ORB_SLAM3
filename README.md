<div align="center">

# 🛰️ Monocular Visual SLAM on Raspberry Pi 4

### ORB-SLAM3 prototype with a Lenovo USB webcam

![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi%204-C51A4A?style=for-the-badge&logo=raspberrypi&logoColor=white)
![OS](https://img.shields.io/badge/OS-Debian%2013%20Trixie-A80030?style=for-the-badge&logo=debian&logoColor=white)
![Arch](https://img.shields.io/badge/Arch-ARM64%20%2F%20aarch64-0A7BBB?style=for-the-badge&logo=arm&logoColor=white)
![Language](https://img.shields.io/badge/Language-C%2B%2B%20%7C%20Python-00599C?style=for-the-badge&logo=cplusplus&logoColor=white)
![Build](https://img.shields.io/badge/Build-CMake-064F8C?style=for-the-badge&logo=cmake&logoColor=white)

> 🎓 Developed during an internship at the **IoT Centre of Excellence**

</div>

---

## 🌈 Overview

This project investigates **monocular Visual SLAM** (Simultaneous Localization and Mapping) on a **Raspberry Pi 4** with a **Lenovo USB webcam** running **ORB-SLAM3**.

The camera supplies live frames. ORB-SLAM3 extracts ORB features, tracks them across frames, estimates camera motion, and builds a sparse 3D map of the scene.

> 💡 **Scope:** This is a visual-SLAM prototype. It is **not** a completed autonomous navigation rover. Rover mounting, ESP32 motor control, wheel encoder fusion, and autonomous navigation are future work.

---

## 🎯 Objectives

| | Goal |
|:-:|---|
| 🧠 | Run ORB-SLAM3 in monocular mode on a Raspberry Pi 4 |
| 📷 | Calibrate the Lenovo webcam and use the calibration in ORB-SLAM3 |
| 📈 | Evaluate initialization, tracking, and map growth in live runs |
| 🤖 | Provide a visual-SLAM foundation for later rover localization |

---

## 🧰 Hardware

### 🍓 Computer

| Item | Value | Source |
|---|---|---|
| Model | Raspberry Pi 4 | Requirements document |
| CPU | ARM Cortex-A72, 4 cores, 1 thread per core | ✅ System report |
| CPU frequency | 600 MHz min, 1800 MHz max (scaling at report time: 33%) | ✅ System report |
| Architecture | aarch64, 64-bit, little-endian | ✅ System report |
| RAM | 7.6 GiB (7.0 GiB free at report time) | ✅ System report |
| Swap | 2.0 GiB | ✅ System report |
| Storage | 29 GB root partition, 22 GB used, 5.7 GB available | ✅ System report |
| Throttling | `throttled=0x0` (no throttling recorded) | ✅ System report |
| Temperature | 45.2 °C at report time | ✅ System report |

### 📷 Camera

| Item | Value | Source |
|---|---|---|
| Camera | Lenovo USB webcam | Requirements document |
| Intended device | `/dev/video0` | Requirements document |
| Capture mode | 640 × 480, MJPG, nominal 30 FPS | Requirements document |
| Mounting | Handheld during tests; **not yet mounted on the rover** | Requirements document |

> ⚠️ **Camera access at report time:** The system report records `Cannot open device /dev/video0`. The device list at that moment showed only Raspberry Pi codec and ISP nodes (`/dev/video10` to `/dev/video31`). The webcam must be connected and confirmed with `v4l2-ctl --list-devices` before each live run. See [Troubleshooting](#-troubleshooting).

---

## 🛠️ Software Stack

| Component | Version | Source |
|---|---|---|
| 🐧 Operating system | Debian GNU/Linux 13 (trixie), version 13.8 | ✅ System report |
| 🧬 Kernel | `6.18.65+rpt-rpi-v8` (aarch64) | ✅ System report |
| 🔨 CMake | 3.31.6 | ✅ System report |
| 🛠️ Compiler | g++ (Debian 14.2.0-19) 14.2.0 | ✅ System report |
| 🐍 Python | 3.13.5 | ✅ System report |
| 🌿 Git | 2.47.3 | ✅ System report |
| 🎞️ OpenCV | 4.10.0 (aarch64, Ninja generator, Release build) | ✅ System report |
| 🎨 Pangolin | Source at `~/robot_slam/src/Pangolin`, cloned from [stevenlovegrove/Pangolin](https://github.com/stevenlovegrove/Pangolin). Not found by `pkg-config` at report time; commit/version not recorded | ⏳ To confirm |
| 🧭 ORB-SLAM3 | Commit `4452a3c` (tag `v1.0-release-2-g4452a3c`), with local changes (see below) | ✅ System report |
| 🧩 Third-party | Sophus, DBoW2, g2o (built under `Thirdparty/`) | ✅ System report |

### 🧭 ORB-SLAM3 source state

The ORB-SLAM3 repository is at upstream commit `4452a3c` ("Update Dependencies.md"). The working tree has **uncommitted local changes**:

| Change | Files |
|---|---|
| Modified | `CMakeLists.txt` |
| Modified | `src/ORBextractor.cc` (feature extractor source) |
| Modified | About 50 example files under `Examples/` and `Examples_old/` |
| Untracked | `CMakeLists.txt.backup` |

> 📌 The modification to `src/ORBextractor.cc` affects feature extraction. Document what changed, or save it as a patch file so the build can be reproduced.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    A["📷 Lenovo USB Webcam"]:::hw --> B["🎞️ Frame Acquisition /dev/video0"]:::sw
    B --> C["⚙️ Camera Config YAML"]:::cfg
    C --> D["🔍 ORB Feature Extraction"]:::sw
    D --> E["🔗 Feature Matching and Initialization"]:::sw
    E --> F["🎯 Tracking and Pose Estimation"]:::sw
    F --> G["🗂️ Local Mapping and Keyframes"]:::map
    G --> H["♻️ Relocalization when needed"]:::map
    G --> I["👀 Pangolin Viewer"]:::viz

    classDef hw fill:#FFB347,stroke:#333,color:#000
    classDef sw fill:#6EC6FF,stroke:#333,color:#000
    classDef cfg fill:#FFE066,stroke:#333,color:#000
    classDef map fill:#9CE37D,stroke:#333,color:#000
    classDef viz fill:#E0A3FF,stroke:#333,color:#000
```

| Colour | Meaning |
|:-:|---|
| 🟧 | Hardware |
| 🟨 | Configuration |
| 🟦 | Vision and tracking |
| 🟩 | Mapping and relocalization |
| 🟪 | Visualization |

### Processing stages

1. **Acquisition:** The webcam provides 640 × 480 frames, nominally at 30 FPS.
2. **Calibration and configuration:** The YAML file supplies the intrinsics, distortion coefficients, image size, and ORB settings.
3. **Feature extraction:** ORB keypoints are detected on an image pyramid (8 levels, scale 1.2) with up to 1000 features per frame.
4. **Initialization:** Matched features from the first frames build the initial map.
5. **Tracking:** Each frame is matched to the map to estimate the camera pose.
6. **Mapping:** Keyframes are created and map points are triangulated and refined.
7. **Relocalization:** After tracking loss, the system tries to recover its pose.
8. **Visualization:** The Pangolin viewer displays the trajectory and map (if the viewer is enabled).

---

## ⚙️ Working Principle

| Concept | What it does | Status in this project |
|---|---|---|
| 🎯 **Tracking** | Estimates camera motion between frames | ✅ Implemented and tested |
| 🗺️ **Mapping** | Builds a sparse map from keyframes | ✅ Implemented and tested |
| ♻️ **Relocalization** | Recovers pose after tracking loss | ✅ Observed in one longer run |
| 📍 **Localization on a moving rover** | Pose estimation during rover motion | ⏳ Not yet tested |
| 🚗 **Autonomous navigation** | Plans and executes motion to a goal | ❌ Not implemented |

### 📷 Pinhole camera model

$$
u = f_x \frac{X}{Z} + c_x, \qquad v = f_y \frac{Y}{Z} + c_y
$$

### 🌀 Lens distortion (Brown–Conrady)

With $x = X/Z$, $y = Y/Z$, $r^2 = x^2 + y^2$:

$$
x_d = x(1 + k_1 r^2 + k_2 r^4 + k_3 r^6) + 2p_1 xy + p_2(r^2 + 2x^2)
$$

$$
y_d = y(1 + k_1 r^2 + k_2 r^4 + k_3 r^6) + p_1(r^2 + 2y^2) + 2p_2 xy
$$

### 📏 Reprojection error

$$
e = \frac{1}{N}\sum_{i=1}^{N} \left\| \mathbf{x}_i - \pi(\mathbf{X}_i, \mathbf{R}, \mathbf{t}) \right\|
$$

### ⚠️ Monocular scale ambiguity

A single camera cannot observe absolute metric scale:

$$
X_{\text{metric}} = s \cdot X_{\text{mono}}
$$

The scale factor $s$ requires an external reference, such as known object size, wheel odometry, or inertial sensing.

---

## 📐 Camera Calibration

### 🏁 Final calibration (53 images)

The final calibration is in `camera_calibration_final.yaml`. Its values match the camera configuration file used by ORB-SLAM3 (checked below).

| Parameter | Value | In ORB-SLAM3 config |
|:-:|:-:|:-:|
| 📐 Resolution | 640 × 480 | `Camera.width` / `Camera.height` ✅ |
| `fx` | 477.3595562277 | `Camera1.fx: 477.35955623` ✅ |
| `fy` | 477.0302499155 | `Camera1.fy: 477.03024992` ✅ |
| `cx` | 336.4053655254 | `Camera1.cx: 336.40536553` ✅ |
| `cy` | 229.9528156184 | `Camera1.cy: 229.95281562` ✅ |
| `k1` | 0.00339058 | `Camera1.k1: 0.00339058` ✅ |
| `k2` | -0.08264889 | `Camera1.k2: -0.08264889` ✅ |
| `p1` | 0.00035751 | `Camera1.p1: 0.00035751` ✅ |
| `p2` | -0.00151147 | `Camera1.p2: -0.00151147` ✅ |
| `k3` | 0.05382116 | `Camera1.k3: 0.05382116` ✅ |
| 📉 RMS error | 0.5035382574 | Not in ORB-SLAM3 config |
| ⭐ Mean reprojection error | **0.3776987975 px** | Not in ORB-SLAM3 config |

> ✅ The intrinsics and distortion values in the configuration file match the final 53-image calibration at the precision shown.

<details>
<summary>📂 Earlier calibration run (45 images), kept for comparison only</summary>

<br>

| Parameter | Value |
|:-:|:-:|
| Valid images | 45 |
| `fx` / `fy` | 475.97906678 / 476.04532967 |
| `cx` / `cy` | 337.16654909 / 228.98043484 |
| `k1`, `k2`, `p1`, `p2`, `k3` | 0.00181501, -0.07594762, 0.00054267, -0.00132825, 0.04575171 |
| RMS error | 1.2250989392 |
| Mean reprojection error | 0.6664788633 px |
| Per-image error (min / max) | 0.1460353569 / 5.0902994874 px |

> ⚠️ Do not mix the 45-image and 53-image results. The 53-image calibration is the current reference.

</details>

### 🧾 Calibration files

| File | Purpose |
|---|---|
| `calibration/calibrate_camera.py` | Runs the checkerboard calibration |
| `calibration/capture_calibration.py` | Captures checkerboard images |
| `calibration/save_final_calibration.py` | Writes the final calibration YAML |
| `calibration/compare_calibrations.py` | Compares the 45- and 53-image runs |
| `calibration/camera_calibration_final.yaml` | Final calibration (53 images) |
| `calibration/camera_calibration.yaml` | Earlier calibration output |
| `calibration/calibration_results_53.txt` | 53-image results |
| `calibration/calibration_results_45.txt` | 45-image results |
| `calibration/comparison_results.txt` | Comparison of the two runs |
| `calibration/images/` | Checkerboard images (`calib_01.jpg` to `calib_53.jpg`) |
| `ORB_SLAM3/Calibration_Tutorial.pdf` | Calibration reference from the ORB-SLAM3 repository |

**Procedure:** Print a checkerboard, capture images from many positions and angles, detect the inner corners, estimate intrinsics and distortion, and record the reprojection error.

---

## 🧩 ORB-SLAM3 Configuration

The configuration file below is listed in the system report. The requirements document identifies it as `~/robot_slam/config/Lenovo_Webcam.yaml`.

### 📷 Camera model

| Setting | Value |
|---|---|
| `Camera.type` | `PinHole` |
| `Camera.RGB` | `0` (grayscale input) |
| `Camera.width` / `Camera.height` | 640 / 480 |
| `Camera.fps` | 30 |

### 🔍 ORB feature extraction

| Setting | Value | Meaning |
|---|:-:|---|
| `ORBextractor.nFeatures` | 1000 | Features per frame |
| `ORBextractor.scaleFactor` | 1.2 | Scale ratio between pyramid levels |
| `ORBextractor.nLevels` | 8 | Pyramid levels |
| `ORBextractor.iniThFAST` | 20 | Initial FAST threshold |
| `ORBextractor.minThFAST` | 7 | Fallback FAST threshold |

### 👀 Viewer settings

| Setting | Value |
|---|:-:|
| `Viewer.KeyFrameSize` | 0.05 |
| `Viewer.KeyFrameLineWidth` | 1.0 |
| `Viewer.GraphLineWidth` | 0.9 |
| `Viewer.PointSize` | 2.0 |
| `Viewer.CameraSize` | 0.08 |
| `Viewer.CameraLineWidth` | 3.0 |
| `Viewer.ViewpointX` / `Y` / `Z` | 0.0 / -0.7 / -1.8 |
| `Viewer.ViewpointF` | 500.0 |

> 📄 The YAML file is the authoritative source. Settings are not copied from EuRoC, KITTI, TUM, RealSense, or other third-party configuration files.

---

## 📁 Repository Structure

The project directory on the Raspberry Pi is `~/robot_slam/`. The recommended repository layout is:

```text
📦 visual-slam-rpi4/
├── 📄 README.md
├── 🙈 .gitignore
├── ⚙️ config/
│   └── Lenovo_Webcam.yaml
├── 📐 calibration/
│   ├── calibrate_camera.py
│   ├── capture_calibration.py
│   ├── save_final_calibration.py
│   ├── compare_calibrations.py
│   ├── camera_calibration_final.yaml
│   ├── calibration_results_53.txt
│   ├── calibration_results_45.txt
│   └── comparison_results.txt
├── 💻 live_camera/          # application source (to confirm files)
├── 🔧 scripts/              # build and run helpers (to add)
├── 🧩 patches/              # ORB-SLAM3 local changes as a patch (to create)
└── 📜 logs/                 # small excerpts and summarized metrics
```

### 📥 Third-party code

| Component | Handling |
|---|---|
| ORB-SLAM3 | Clone from `https://github.com/UZ-SLAMLab/ORB_SLAM3.git`, then apply the local patch |
| Pangolin | Clone from `https://github.com/stevenlovegrove/Pangolin` (local copy at `~/robot_slam/src/Pangolin`) |
| Sophus, DBoW2, g2o | Built as part of ORB-SLAM3 `Thirdparty/` |

### 🚫 Not to be committed

| Item | Reason |
|---|---|
| `ORB_SLAM3/build/`, `Thirdparty/*/build/`, `Pangolin/build/`, `live_camera/build/` | Generated build output |
| `lib/libDBoW2.so`, `Thirdparty/g2o/lib/libg2o.so` | Compiled binaries |
| `CMakeLists.txt.backup` | Backup file |
| `backup/`, `backups/` directories | Backup archives |
| `Vocabulary/` ORB vocabulary file | Large file; download separately or use Git LFS |
| `calibration/images/` | Image collection; include only if you intend to share it |
| `live_camera/*.log` | Raw logs are large; keep only summarized excerpts |
| Personal paths, usernames, network details | Privacy |

---

## 🚀 Installation and Build

> ⚠️ Commands below are taken from the system report or are standard checks. Confirm each build step against your working build before publishing.

### 🍓 On the Raspberry Pi terminal

```bash
# 1. Record the system (already captured in the report)
uname -a
lscpu
free -h
cat /etc/os-release

# 2. Record tool versions
cmake --version
g++ --version
python3 --version
pkg-config --modversion opencv4

# 3. Check the camera
v4l2-ctl --list-devices
ls -l /dev/video*
```

### 🧱 Build order

1. **Pangolin:** build from `~/robot_slam/src/Pangolin/` (upstream: `stevenlovegrove/Pangolin`). Record the commit with `git -C ~/robot_slam/src/Pangolin log -1 --oneline` and the build steps. Pangolin was not detected by `pkg-config` at report time.
2. **OpenCV 4.10.0:** installed system-wide.
3. **ORB-SLAM3:** build `Thirdparty/DBoW2`, `Thirdparty/g2o`, and `Thirdparty/Sophus`, then the main project in `src/ORB_SLAM3/build/`.
4. **Application:** build `live_camera/` with CMake.

*Exact build commands are to be added once recorded from the working build.*

---

## ▶️ Running the Application

Required inputs:

| Input | Path |
|---|---|
| Camera | `/dev/video0` (Lenovo USB webcam) |
| Configuration | `~/robot_slam/config/Lenovo_Webcam.yaml` |
| ORB vocabulary | `~/robot_slam/src/ORB_SLAM3/Vocabulary/` |
| Executable and run command | *to be recorded* |

*The exact run command is not in the report and will be added once recorded.*

---

## 🧪 Test Methodology

| Item | Recorded |
|---|---|
| Camera | Lenovo USB webcam, `/dev/video0` |
| Resolution and format | 640 × 480, MJPG |
| Nominal capture rate | 30 FPS (camera setting, **not** the SLAM processing rate) |
| Mounting | Handheld |
| Six-movement diagnostic | Short run; movement details to document |
| Longer run | `tracking_test.log`, 6,330 frames |
| Scene | To be documented |
| FPS measurement method | To be documented |

### 📝 Log files

| File | Size | Status |
|---|---|---|
| `live_camera/stage2_feature_baseline.log` | 77,824 bytes | ✅ Listed in report |
| `live_camera/tracking_test.log` | 31,353 bytes | ✅ Listed in report |
| `live_camera/tracking_test_previous.log` | 37,147 bytes | ✅ Listed in report |

> 📌 The report lists these files but does not include their contents. The results below come from the requirements document, which cites the log excerpts. Check them against the full logs before publishing.

---

## 📊 Experimental Results

### 🧪 Runtime tests

| 🏷️ Test | 🎞️ Frames | ⚡ Processing FPS | 🧭 Tracking state | 🛑 Failures | 📝 Summary |
|---|:-:|:-:|---|---|---|
| **Six-movement diagnostic** | 68 in state 2, 1 in state 1 | ≈ 16.5 – 18.4 | Initialization successful | 0 in this short test | Short run; not a sustained performance figure |
| **`tracking_test.log`** (longer run) | 6,330 | 14.96 | State 3 | Repeated `Fail to track local map!` | Tracking loss, then `Relocalized!!` |

> ⚠️ The longer run shows **tracking loss and recovery**. It is not a failure-free demonstration.

### 🔄 Tracking states

| State | Meaning in this project's log interpretation |
|:-:|---|
| 1 | Not initialized |
| 2 | Tracking OK |
| 3 | Lost tracking (recently lost) |

> 🔎 In the upstream ORB-SLAM3 source, the tracking-state enum assigns state 3 to `RECENTLY_LOST`. Confirm this against the enum in the version you built.

### 📈 Summary of observations

| 📏 Metric | ✅ What can be stated |
|---|---|
| Map initialization | Succeeded in the six-movement diagnostic |
| Failures | 0 in the short diagnostic; repeated local-map failures in the longer run |
| Relocalization | Occurred in the longer run |
| Processing FPS | ≈ 16.5 – 18.4 (short diagnostic); 14.96 (6,330-frame run) |
| Limitation | Tracking depends on visual conditions and motion; mounted-camera tests are still needed |

### 📷 Screenshots and visualizations

No screenshots or videos are included in the uploaded report. Add them to `docs/` once captured (tracking window, Pangolin map, and checkerboard calibration).

---

## 📊 Performance Evaluation

| 📏 Item | 📈 Value | 🏷️ Status |
|---|:-:|---|
| Thermal state | 45.2 °C, no throttling (`0x0`) | ✅ Recorded |
| Memory headroom | 7.0 GiB free of 7.6 GiB at report time | ✅ Recorded |
| CPU and memory during a SLAM run | *not recorded* | ⏳ To measure |
| Longer-run stability | 6,330 frames with tracking loss | ⚠️ Partial |
| Mounted-camera tests | *not yet done* | ⏳ |

> 📌 Do not treat the nominal 30 FPS camera setting as the ORB-SLAM3 processing rate.

---

## 🧗 Troubleshooting

| Symptom | Cause in this project | Action |
|---|---|---|
| `Cannot open device /dev/video0` | Webcam not detected at report time; only Pi codec and ISP nodes listed | Reconnect the webcam, then run `v4l2-ctl --list-devices` and confirm the device number |
| `pkg-config` cannot find `pangolin` | Pangolin not installed or its `.pc` file is not in `PKG_CONFIG_PATH` | Build Pangolin, then add its install path to `PKG_CONFIG_PATH` |
| `Fail to track local map!` | Tracking loss under motion or poor view | Move more slowly, add texture to the scene, avoid fast rotation |
| `Relocalized!!` | Tracking recovered after loss | Expected recovery behaviour; count and report occurrences |
| Dynamic objects in view | People or moving objects affect feature matches | Record scenes with static structure where possible |

---

## ⚠️ Current Limitations

- 📏 **Monocular scale:** map distances are relative unless an external reference is added.
- 🏃 **Tracking loss:** repeated local-map failures occurred in the longer run.
- 📷 **Handheld testing only:** the camera is not yet mounted on the rover.
- 🔌 **Camera availability:** `/dev/video0` could not be opened at the time of the system report.
- 🧭 **Local ORB-SLAM3 changes:** `src/ORBextractor.cc` and several files are modified and uncommitted.
- 🧍 **Dynamic content** in the scene can affect tracking and map quality.
- 🧭 **No autonomous navigation** is implemented.

---

## 🤖 Rover Integration

| Status | Work |
|---|---|
| ✅ **Completed** | Standalone monocular visual-SLAM prototype on Raspberry Pi 4 with a Lenovo webcam |
| ⏳ **Pending** | Camera mounted on the rover, ESP32 interface, wheel encoder integration, visual and wheel odometry fusion, autonomous navigation |

---

## 🔮 Future Development

1. 📌 Mount the webcam securely on the rover.
2. 🔌 Connect the Raspberry Pi 4 to the ESP32 main controller.
3. 📡 Establish communication between the SLAM system and the rover controller.
4. ⚙️ Integrate wheel encoders.
5. 🔀 Explore visual odometry and wheel odometry fusion.
6. 🧪 Evaluate localization during real rover motion.
7. 🧭 Develop autonomous navigation.

---

## 🙏 Acknowledgements

This project was developed as part of an internship at the **IoT Centre of Excellence**.

I thank my mentors at the IoT Centre of Excellence for their guidance.

- **[Mentor 1 name]** suggested the project idea.
- **[Mentor 2 name]** provided additional guidance.

> 📌 Confirm the spelling and titles of both mentors before publishing.

---

## 👤 Author

<div align="center">

### **Haridharan D**

![Email](https://img.shields.io/badge/Email-dharidharan07%40gmail.com-D14836?style=flat-square&logo=gmail&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-Haridharan--D-181717?style=flat-square&logo=github&logoColor=white)

🎓 Chennai Institute of Technology

📧 [dharidharan07@gmail.com](mailto:dharidharan07@gmail.com) · 🐙 [github.com/Haridharan-D](https://github.com/Haridharan-D)

</div>

---

## 📚 References and Dependencies

- 🧭 [ORB-SLAM3](https://github.com/UZ-SLAMLab/ORB_SLAM3). Local modifications are documented above.
- 🎨 [Pangolin](https://github.com/stevenlovegrove/Pangolin)
- 🎞️ [OpenCV](https://opencv.org/) 4.10.0
- 🐧 [Debian GNU/Linux 13 (Trixie)](https://www.debian.org/)
- 📖 Brown, D. C. (1966). *Decentering distortion of lenses.* Photogrammetric Engineering.

---

## 📜 License

ORB-SLAM3 is distributed by its authors under the GPLv3 license. Confirm the repository's `LICENSE` file and preserve upstream attribution for ORB-SLAM3, Pangolin, Sophus, DBoW2, and g2o before publishing.

---

<div align="center">

⭐ If this project helps you, consider giving it a star! ⭐

![Made with](https://img.shields.io/badge/Made%20with-C%2B%2B%20%26%20Python-blueviolet?style=flat-square)

</div>
