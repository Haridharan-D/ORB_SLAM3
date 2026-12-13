
#include <iostream>
#include <iomanip>
#include <chrono>
#include <csignal>
#include <csignal>
#include <opencv2/opencv.hpp>
#include "System.h"

volatile std::sig_atomic_t running = 1;

void handleSignal(int signal)
{
    running = 0;
}

int main(int argc, char **argv)
{
    if (argc != 4)
    {
        std::cerr << "Usage: ./webcam_slam "
                  << "vocabulary_path settings_path camera_id\n";
        return 1;
    }

    const std::string vocabulary = argv[1];
    const std::string settings = argv[2];
    const int camera_id = std::stoi(argv[3]);

    std::signal(SIGINT, handleSignal);

    // 1. Open USB webcam
    cv::VideoCapture camera(camera_id, cv::CAP_V4L2);

    if (!camera.isOpened())
    {
        std::cerr << "ERROR: Cannot open camera "
                  << camera_id << std::endl;
        return 1;
    }

    // Request the calibrated camera format
    camera.set(cv::CAP_PROP_FOURCC,
               cv::VideoWriter::fourcc('M', 'J', 'P', 'G'));

    camera.set(cv::CAP_PROP_FRAME_WIDTH, 640);
    camera.set(cv::CAP_PROP_FRAME_HEIGHT, 480);
    camera.set(cv::CAP_PROP_FPS, 30);

    const int width =
        static_cast<int>(camera.get(cv::CAP_PROP_FRAME_WIDTH));

    const int height =
        static_cast<int>(camera.get(cv::CAP_PROP_FRAME_HEIGHT));

    const double fps = camera.get(cv::CAP_PROP_FPS);

    std::cout << "Camera opened successfully\n";
    std::cout << "Resolution: " << width << " x " << height << "\n";
    std::cout << "Reported FPS: " << fps << "\n";

    if (width != 640 || height != 480)
    {
        std::cerr << "ERROR: Camera resolution does not match "
                  << "the calibration resolution (640x480).\n";
        camera.release();
        return 1;
    }

    // 2. Initialize ORB-SLAM3 in monocular mode
    std::cout << "\nInitializing ORB-SLAM3...\n";

    ORB_SLAM3::System SLAM(
        vocabulary,
        settings,
        ORB_SLAM3::System::MONOCULAR,
        true
    );

    std::cout << "ORB-SLAM3 initialized.\n";
    std::cout << "Press Ctrl+C to stop.\n\n";

    // 3. Timestamp reference
    const auto start_time = std::chrono::steady_clock::now();

    int frame_count = 0;
    auto report_time = start_time;

    cv::Mat frame;

    // 4. Live monocular SLAM loop
    while (running)
    {
        if (!camera.read(frame) || frame.empty())
        {
            std::cerr << "WARNING: Failed to capture frame.\n";
            continue;
        }

        const auto current_time =
            std::chrono::steady_clock::now();

        const double timestamp =
            std::chrono::duration<double>(
                current_time - start_time
            ).count();

        // Pass the captured BGR frame to ORB-SLAM3
        SLAM.TrackMonocular(frame, timestamp);

        frame_count++;

        // Report processing rate every 30 frames
        if (frame_count % 30 == 0)
        {
            const double elapsed =
                std::chrono::duration<double>(
                    current_time - report_time
                ).count();

            const double processing_fps =
                30.0 / elapsed;

            std::cout << "Frames: " << frame_count
                      << " | Processing FPS: "
                      << std::fixed << std::setprecision(2)
                      << processing_fps
                      << " | Tracking state: "
                      << SLAM.GetTrackingState()
                      << std::endl;

            report_time = current_time;
        }
    }

    // 5. Graceful shutdown
    std::cout << "\nStopping camera...\n";

    camera.release();

    std::cout << "Shutting down ORB-SLAM3...\n";
    SLAM.Shutdown();

    std::cout << "SLAM shutdown complete.\n";

    return 0;
}
