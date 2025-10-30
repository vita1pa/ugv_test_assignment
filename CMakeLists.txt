cmake_minimum_required(VERSION 3.14)
project(ugv_test)

set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find OpenCV either from system (apt) or from Conda when presets provide hints.
find_package(OpenCV REQUIRED COMPONENTS highgui)
message(STATUS "Using OpenCV: ${OpenCV_VERSION}")

add_executable(main src/main.cpp)
target_include_directories(main PRIVATE ${OpenCV_INCLUDE_DIRS})
target_link_libraries(main PRIVATE ${OpenCV_LIBS})