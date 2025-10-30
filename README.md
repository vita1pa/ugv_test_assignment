# UGV Camera OSD Application

A real-time camera application with on-screen display (OSD) features and a web-based configuration interface. The app captures video from a camera, overlays custom text and a rotating compass indicator, and provides a Flask web UI for live configuration.

## Features

- **Real-time camera feed** with configurable resolution (640x480, 1280x720)
- **Custom text overlay** (bottom-left) with configurable color
- **Rotating compass indicator** (top-right) with adjustable speed and optional reverse rotation
- **Web UI** for live configuration (Flask-based, no restart required)
- **Dual build system**: supports both Conda (reproducible, cross-platform) and system (apt) OpenCV/Python

## Prerequisites

- System (apt):
  - OpenCV: `sudo apt update && sudo apt install libopencv-dev`
  - Flask (optional, for web): `sudo apt install python3-flask`
- Conda: handled automatically by `setup.sh` when choosing Conda mode.


## Quick Start

> **Tip:** For the most convenient workflow, use the built-in **Task Runner** in VS Code (Terminal → Run Task or `Ctrl+Shift+P` → "Tasks: Run Task"). All build and run steps are available as named tasks—no need to type commands manually!

By default, you can use `./setup.sh auto` to let the script choose the best workflow (system OpenCV if available, otherwise Conda). Alternatively, you can explicitly select a workflow as shown below.


### 1) Conda workflow (C++ & Flask)

Setup and build:

```bash
./setup.sh conda
```

VS Code tasks:
- `build` – builds C++ against Conda OpenCV
- `run_main` – runs the built C++ binary
- `run_flask` – runs Flask using Conda Python

**Manual:**

> **Note:** The path `$HOME/miniconda3/bin/conda` assumes Miniconda is installed in your home directory. If you use Anaconda or have Conda installed elsewhere, adjust the path accordingly, or use just `conda` if it is available in your `PATH` (which `setup.sh` attempts to ensure).

```bash
$HOME/miniconda3/bin/conda run -n ugv-cpp cmake --preset conda-release
$HOME/miniconda3/bin/conda run -n ugv-cpp cmake --build build/conda-release --config Release
$HOME/miniconda3/bin/conda run -n ugv-cpp ./build/conda-release/main --camera /dev/video0 -cr
$HOME/miniconda3/bin/conda run -n ugv-cpp python -u web/app.py
```


### 2) System (apt) workflow

Install dependencies:

```bash
sudo apt update
sudo apt install libopencv-dev python3-opencv python3-flask
```

Build and run:

```bash
./setup.sh system
```

VS Code tasks:
- `build_system` – builds C++ against apt OpenCV
- `run_main_system` – runs the apt-built C++ binary
- `run_flask_system` – runs Flask using system Python

**Manual:**

```bash
cmake --preset system-release
cmake --build build/system-release --config Release
./build/system-release/main --camera /dev/video0 -cr
python3 -u web/app.py
```


## Modes with setup.sh

- `./setup.sh auto` – default; uses system OpenCV if present, else Conda
- `./setup.sh system` – force system (apt) build (requires libopencv-dev)
- `./setup.sh conda` – use Conda env and dependencies


## Notes

- You can switch between Conda and system builds at any time.
- Flask web can run from either Conda or system Python.
- If you add new Python deps, add `requirements.txt` (Conda) or install via `pip`/`apt` (system).

## Web UI Login

The Flask app uses a simple login for both setups (Conda and System):

- Username: `admin`
- Password: not required (leave empty)

Open the app in your browser (default: http://127.0.0.1:5000) and use the credentials above.