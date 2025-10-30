#!/usr/bin/env bash
set -euo pipefail

# setup.sh - bootstrap Miniconda (if needed), create/update conda env, install pip deps, and build C++ project

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_ROOT"

# Miniconda install location
MINICONDA_DIR="$HOME/miniconda3"
CONDA_BIN="$MINICONDA_DIR/bin/conda"
ENV_NAME="ugv-cpp"

# Download and install Miniconda if conda is not found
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

echo "Updating/creating conda environment: $ENV_NAME"
conda env update -f environment.yml --prune

echo "Installing pip dependencies (if any)"
conda run -n "$ENV_NAME" pip install --upgrade pip
if [ -f requirements.txt ]; then
    conda run -n "$ENV_NAME" pip install -r requirements.txt
fi

echo "Building C++ project with CMake (using conda environment)"
conda run -n "$ENV_NAME" cmake --preset conda-release
conda run -n "$ENV_NAME" cmake --build build/conda-release --config Release

echo "Setup complete. To activate the environment, run:"
echo "  conda activate $ENV_NAME"
# Initialize conda for future interactive shells (optional but recommended)
if ! grep -q "conda initialize" "$HOME/.bashrc" 2>/dev/null; then
  echo "Initializing conda for future shells (writing to ~/.bashrc)"
  "$CONDA_BIN" init bash >/dev/null 2>&1 || true
fi

echo "Note: VS Code tasks are configured to use $HOME/miniconda3/bin/conda directly,"
echo "so they work even in non-interactive shells. Your terminals will have conda"
echo "after you start a new shell (or 'source ~/.bashrc')."