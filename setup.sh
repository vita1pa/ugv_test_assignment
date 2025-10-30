#!/usr/bin/env bash
set -euo pipefail

# Enable fast parallel builds by default (can be overridden by env)
if [ -z "${VCPKG_MAX_CONCURRENCY-}" ]; then
  export VCPKG_MAX_CONCURRENCY="$(nproc)"
fi
if [ -z "${CMAKE_BUILD_PARALLEL_LEVEL-}" ]; then
  export CMAKE_BUILD_PARALLEL_LEVEL="$(nproc)"
fi

# Enable vcpkg binary caching (use default local cache)
export VCPKG_BINARY_SOURCES="clear;default,readwrite"

echo "Parallel builds: VCPKG_MAX_CONCURRENCY=$VCPKG_MAX_CONCURRENCY, CMAKE_BUILD_PARALLEL_LEVEL=$CMAKE_BUILD_PARALLEL_LEVEL"

# setup.sh - bootstrap vcpkg (per-user), install deps, build, and prepare python venv

VCPKG_DIR="${VCPKG_DIR:-$HOME/Documents/vcpkg}"

# Calculate PROJECT_ROOT first, before any cd
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "Using vcpkg dir: $VCPKG_DIR"
unset VCPKG_ROOT  # Suppress mismatch warning

if [ ! -d "$VCPKG_DIR" ]; then
    git clone https://github.com/microsoft/vcpkg.git "$VCPKG_DIR"
fi

cd "$VCPKG_DIR"
./bootstrap-vcpkg.sh

# Return to project root
cd "$PROJECT_ROOT"

# Debug: Confirm cwd and file
echo "Current dir for vcpkg: $(pwd)"
ls vcpkg.json || echo "Warning: vcpkg.json not found—creating minimal!"

# Create minimal manifest if missing
if [ ! -f "vcpkg.json" ]; then
    "$VCPKG_DIR/vcpkg" new --application
fi

# Prefer manifest mode
if [ -x "$VCPKG_DIR/vcpkg" ]; then
    echo "Installing vcpkg manifest dependencies (if any)..."
    "$VCPKG_DIR/vcpkg" install --triplet x64-linux
else
    echo "vcpkg not found at $VCPKG_DIR/vcpkg; please check bootstrap output."
fi

echo "Configuring and building the C++ project"
echo "CMake version: $(cmake --version | head -1)"  # Debug version
echo "Current dir for CMake: $(pwd)"  # Should be project root

if cmake --help | grep -q -- '--preset'; then
    cmake --preset linux-release
    cmake --build build/linux-release --config Release
else
    mkdir -p build && cd build
    cmake "${PROJECT_ROOT}" -DCMAKE_TOOLCHAIN_FILE="$VCPKG_DIR/scripts/buildsystems/vcpkg.cmake"  # Use full path, avoid ..
    cmake --build . --config Release
fi

echo "Setting up Python virtual environment"
if command -v python3 >/dev/null 2>&1; then
    python3 -m venv .venv
    # shellcheck source=/dev/null
    source .venv/bin/activate
    cd ..
    pip install --upgrade pip
    pip install -r requirements.txt
else
    echo "python3 is not found; please install Python3 and run:"
    echo "  python3 -m venv .venv && source .venv/bin/activate && pip install -r ./requirements.txt"
fi