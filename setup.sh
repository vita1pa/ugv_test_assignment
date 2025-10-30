#!/usr/bin/env bash
set -euo pipefail

# setup.sh - bootstrap build using either system (apt) OpenCV or Conda OpenCV.
# Usage: ./setup.sh [auto|system|conda]
#  - auto   : prefer system OpenCV if found, otherwise fallback to Conda (default)
#  - system : build against system OpenCV (requires libopencv-dev installed)
#  - conda  : install/use Miniconda env and build against Conda OpenCV

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_ROOT"

MODE="${1:-auto}"

# Miniconda install location
MINICONDA_DIR="$HOME/miniconda3"
CONDA_BIN="$MINICONDA_DIR/bin/conda"
ENV_NAME="ugv-cpp"

has_system_opencv() {
    pkg-config --exists opencv4 2>/dev/null || [ -d "/usr/lib/x86_64-linux-gnu/cmake/opencv4" ]
}

ensure_conda() {
    if ! command -v conda >/dev/null 2>&1; then
            echo "Conda not found. Installing Miniconda..."
            if [ ! -d "$MINICONDA_DIR" ]; then
                    wget --quiet https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O /tmp/miniconda.sh
                    bash /tmp/miniconda.sh -b -p "$MINICONDA_DIR"
                    rm /tmp/miniconda.sh
            fi
            export PATH="$MINICONDA_DIR/bin:$PATH"
            hash -r
    fi
    # Ensure conda is initialized
    eval "$($CONDA_BIN shell.bash hook)"
}

build_with_system() {
    echo "Building with system (apt) OpenCV"
    if ! has_system_opencv; then
        echo "System OpenCV not found. Please install it first:"
        echo "  sudo apt update && sudo apt install libopencv-dev"
        exit 1
    fi
    cmake --preset system-release
    cmake --build build/system-release --config Release
}

build_with_conda() {
    echo "Building with Conda OpenCV"
    ensure_conda
    echo "Updating/creating conda environment: $ENV_NAME"
    conda env update -f environment.yml --prune
    echo "Installing pip dependencies (if any)"
    conda run -n "$ENV_NAME" pip install --upgrade pip
    if [ -f requirements.txt ]; then
            conda run -n "$ENV_NAME" pip install -r requirements.txt
    fi
    conda run -n "$ENV_NAME" cmake --preset conda-release
    conda run -n "$ENV_NAME" cmake --build build/conda-release --config Release
    echo "Setup complete. To activate the environment, run:"
    echo "  conda activate $ENV_NAME"
    if ! grep -q "conda initialize" "$HOME/.bashrc" 2>/dev/null; then
        echo "Initializing conda for future shells (writing to ~/.bashrc)"
        "$CONDA_BIN" init bash >/dev/null 2>&1 || true
    fi
    echo "Note: VS Code tasks for conda use $HOME/miniconda3/bin/conda directly."
}

case "$MODE" in
    system)
        build_with_system ;;
    conda)
        build_with_conda ;;
    auto)
        if has_system_opencv; then build_with_system; else build_with_conda; fi ;;
    *)
        echo "Unknown mode: $MODE (use auto|system|conda)"; exit 2 ;;
esac