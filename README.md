# Camera OSD Test Project

This project demonstrates a camera application with On-Screen Display (OSD) features and a web interface for configuration.

## Prerequisites

- OpenCV (with development files)
- Python 3.x
- Flask (Python web framework)
- CMake
- C++ compiler (g++ or clang++)

## Installation

1. Install OpenCV and development files:
```bash
sudo apt-get update
sudo apt-get install libopencv-dev python3-opencv
```

2. Install Python dependencies:
```bash
pip install flask
```

## Building the Project

1. Open the project in VS Code
2. Press `Ctrl+Shift+B` or run the "build" task to build the C++ program
   - This will create a `build` directory and compile the program

## Running the Application

1. Start the Flask web server:
   - Run the "run_flask" task in VS Code
   - The server will start on http://localhost:5000

2. Start the camera program:
   - Run the "run_main" task in VS Code
   - Or from terminal: `./build/main --camera /dev/video0`
   - Add `-cr` flag to reverse compass rotation

## Web Interface

1. Access http://localhost:5000 in your browser
2. Login with username: `admin` (no password required)
3. Configure settings:
   - Resolution (640x480 or 1280x720)
   - Text color (RGB color picker)
   - OSD text content
   - Compass rotation speed

## Configuration

The `config.json` file stores all settings:
```json
{
    "resolution": "640x480",
    "text_color": [255, 0, 0],
    "osd_text": "Hello Test Work!",
    "compass_speed": 10
}
```

## Features

- Real-time camera feed with OSD
- Configurable text overlay (bottom-left corner)
- Rotating compass indicator (top-right corner)
- Web interface for settings
- Configuration persistence via JSON
- Automatic program restart on settings change

## Controls

- Press 'q' in the camera window to quit the program
- Changes in web interface are applied immediately