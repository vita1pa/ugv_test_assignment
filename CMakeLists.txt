cmake_minimum_required(VERSION 3.14)
project(ugv_test)

set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(OpenCV REQUIRED)  # vcpkg will make this find the pinned version

add_executable(main src/main.cpp)
target_link_libraries(main PRIVATE ${OpenCV_LIBS})  # Links core, imgproc, etc., as enabled in vcpkg