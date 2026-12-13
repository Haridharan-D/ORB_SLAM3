
cmake_minimum_required(VERSION 3.10)

project(Lenovo_Webcam_SLAM)

set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

set(ORB_SLAM3_ROOT
    "/home/hunter/robot_slam/src/ORB_SLAM3"
)

find_package(OpenCV 4.4 REQUIRED)
find_package(Eigen3 3.1 REQUIRED)
find_package(Pangolin REQUIRED)

add_executable(webcam_slam webcam_slam.cpp)

target_include_directories(webcam_slam PRIVATE
    ${ORB_SLAM3_ROOT}
    ${ORB_SLAM3_ROOT}/include
    ${ORB_SLAM3_ROOT}/include/CameraModels
    ${ORB_SLAM3_ROOT}/Thirdparty/Sophus
    ${ORB_SLAM3_ROOT}/Thirdparty/DBoW2
    ${ORB_SLAM3_ROOT}/Thirdparty/g2o
    ${EIGEN3_INCLUDE_DIR}
    ${Pangolin_INCLUDE_DIRS}
)

target_link_libraries(webcam_slam PRIVATE
    ${ORB_SLAM3_ROOT}/lib/libORB_SLAM3.so
    ${OpenCV_LIBS}
    ${Pangolin_LIBRARIES}
    Eigen3::Eigen
)

set_target_properties(webcam_slam PROPERTIES
    BUILD_RPATH
    "${ORB_SLAM3_ROOT}/lib;${ORB_SLAM3_ROOT}/Thirdparty/DBoW2/lib;${ORB_SLAM3_ROOT}/Thirdparty/g2o/lib"
)
