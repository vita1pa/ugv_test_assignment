cmake_minimum_required(VERSION 3.14)
project(ugv_test)

set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Note: Prefer passing a vcpkg toolchain file at configure time:
#   -DCMAKE_TOOLCHAIN_FILE=$HOME/vcpkg/scripts/buildsystems/vcpkg.cmake
# or use the provided CMakePresets.json which sets a sensible default.

# Try to find OpenCV >= 4.10. If not found, provide a helpful error that points
# to vcpkg or system package manager instructions.

# Hint OpenCV location to find_package when using vcpkg
if(DEFINED VCPKG_INSTALLED_DIR)
    set(OpenCV_ROOT "${VCPKG_INSTALLED_DIR}/${VCPKG_TARGET_TRIPLET}/share/opencv4")
endif()

find_package(OpenCV 4.10 QUIET COMPONENTS highgui)
if(NOT OpenCV_FOUND)
    # Try once more without version to detect an older installed version
    find_package(OpenCV QUIET COMPONENTS highgui)
    if(OpenCV_FOUND)
        if(OpenCV_VERSION VERSION_LESS "4.10")
            message(FATAL_ERROR "Found OpenCV ${OpenCV_VERSION} but this project requires OpenCV >= 4.10.\n"
                "Please install a newer OpenCV. Recommended: use vcpkg (see README).\n"
                "Example (Linux/mac):\n  git clone https://github.com/microsoft/vcpkg.git $${HOME}/vcpkg && \\n+  $${HOME}/vcpkg/bootstrap-vcpkg.sh && \\n+  $${HOME}/vcpkg/vcpkg install opencv4")
        else()
            # Shouldn't get here, but safe-guard
            message(FATAL_ERROR "OpenCV found but unknown issue occurred.")
        endif()
    else()
        message(FATAL_ERROR "OpenCV >= 4.10 not found.\n"
            "Recommended: install via vcpkg (easy, per-user):\n  git clone https://github.com/microsoft/vcpkg.git $${HOME}/vcpkg && \\n+  $${HOME}/vcpkg/bootstrap-vcpkg.sh && \\n+  $${HOME}/vcpkg/vcpkg install opencv4\n\n"
            "Alternatively install system packages (Linux):\n  sudo apt-get install libopencv-dev python3-opencv\n\n"
            "If you installed vcpkg, re-run cmake with: -DCMAKE_TOOLCHAIN_FILE=$${HOME}/vcpkg/scripts/buildsystems/vcpkg.cmake")
    endif()
endif()

message(STATUS "Using OpenCV: ${OpenCV_VERSION}")

add_executable(main src/main.cpp)
target_include_directories(main PRIVATE ${OpenCV_INCLUDE_DIRS})
target_link_libraries(main PRIVATE ${OpenCV_LIBS})  # Links core, imgproc, etc., as enabled in vcpkg