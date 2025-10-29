#include <opencv2/opencv.hpp>
#include <fstream>
#include <iostream>
#include <string>

// Structure to hold configuration
struct Config {
    std::string resolution;
    cv::Scalar textColor;
    std::string osdText;
    double compassSpeed;
};

// Function to parse resolution string (e.g., "640x480")
void parseResolution(const std::string& res, int& width, int& height) {
    size_t x_pos = res.find('x');
    if (x_pos != std::string::npos) {
        width = std::stoi(res.substr(0, x_pos));
        height = std::stoi(res.substr(x_pos + 1));
    }
}

// Function to read configuration from JSON file
Config readConfig() {
    Config config;
    std::ifstream file("config.json");
    if (!file.is_open()) {
        std::cerr << "Error: Cannot open config.json" << std::endl;
        exit(1);
    }

    // Read the entire file into a string
    std::string content((std::istreambuf_iterator<char>(file)),
                        std::istreambuf_iterator<char>());
    file.close();

    // Parse JSON (simple parsing, assuming valid JSON)
    size_t pos;
    
    // Get resolution
    pos = content.find("\"resolution\"");
    pos = content.find("\"", pos + 12) + 1;
    size_t end_pos = content.find("\"", pos);
    config.resolution = content.substr(pos, end_pos - pos);

    // Get text color
    pos = content.find("[", content.find("\"text_color\"")) + 1;
    int r = std::stoi(content.substr(pos));
    pos = content.find(",", pos) + 1;
    int g = std::stoi(content.substr(pos));
    pos = content.find(",", pos) + 1;
    int b = std::stoi(content.substr(pos));
    config.textColor = cv::Scalar(b, g, r);  // BGR format in OpenCV

    // Get OSD text
    pos = content.find("\"osd_text\"");
    pos = content.find("\"", pos + 10) + 1;
    end_pos = content.find("\"", pos);
    config.osdText = content.substr(pos, end_pos - pos);

    // Get compass speed
    pos = content.find("\"compass_speed\"");
    pos = content.find(":", pos) + 1;
    config.compassSpeed = std::stod(content.substr(pos));

    return config;
}

int main(int argc, char** argv) {
    // Parse command line arguments
    std::string cameraPath;
    bool reverseCompass = false;

    for (int i = 1; i < argc; i++) {
        std::string arg = argv[i];
        if (arg == "--camera" && i + 1 < argc) {
            cameraPath = argv[++i];
        } else if (arg == "-cr") {
            reverseCompass = true;
        }
    }

    if (cameraPath.empty()) {
        std::cerr << "Error: Camera path is required (--camera /dev/video0)" << std::endl;
        return 1;
    }

    // Read configuration
    Config config = readConfig();

    // Initialize video capture
    cv::VideoCapture cap(cameraPath);
    if (!cap.isOpened()) {
        std::cerr << "Error: Cannot open camera" << std::endl;
        return 1;
    }

    // Set resolution
    int width, height;
    parseResolution(config.resolution, width, height);
    cap.set(cv::CAP_PROP_FRAME_WIDTH, width);
    cap.set(cv::CAP_PROP_FRAME_HEIGHT, height);

    // Initial compass angle
    double angle = 0.0;
    int64 lastTime = cv::getTickCount();

    while (true) {
        cv::Mat frame;
        cap >> frame;
        if (frame.empty()) break;

        // Calculate compass rotation
        int64 currentTime = cv::getTickCount();
        double deltaTime = (currentTime - lastTime) / cv::getTickFrequency();
        lastTime = currentTime;

        angle += (reverseCompass ? -1 : 1) * config.compassSpeed * deltaTime;
        if (angle >= 360.0) angle -= 360.0;
        if (angle < 0.0) angle += 360.0;

        // Draw compass in top-right corner
        int compassRadius = std::min(width, height) / 15;
        cv::Point compassCenter(width - compassRadius - 10, compassRadius + 10);
        
        // Draw compass circle
        cv::circle(frame, compassCenter, compassRadius, cv::Scalar(255, 255, 255), 2);
        
        // Draw compass arrow
        double radians = angle * CV_PI / 180.0;
        cv::Point arrowEnd(
            compassCenter.x + static_cast<int>(compassRadius * 0.8 * sin(radians)),
            compassCenter.y - static_cast<int>(compassRadius * 0.8 * cos(radians))
        );
        cv::line(frame, compassCenter, arrowEnd, cv::Scalar(0, 0, 255), 2);

        // Add text overlay in bottom-left corner
        cv::putText(frame, config.osdText,
                   cv::Point(10, height - 10),
                   cv::FONT_HERSHEY_SIMPLEX, 1.0,
                   config.textColor, 2);

        // Show frame
        cv::imshow("Camera Feed", frame);

        // Break loop on 'q' check if window is open
        int key = cv::waitKey(1);
        if (key == 'q' || key == 27) {  // 'q' or Esc
            break;
        }
        if (cv::getWindowProperty("Camera Feed", cv::WND_PROP_AUTOSIZE) == -1) {   // Window was closed through (X)
            break;
        }
    }
    
    cap.release();
    cv::destroyAllWindows();
    return 0;
}