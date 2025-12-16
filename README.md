# Hands-Free Media Control

Multimodal Gesture Interaction for Timeline Scrubbing and Playback Speed Adjustment

## Overview

This project implements a hands-free media control system that uses computer vision and gesture recognition to control video playback. Users can scrub through video timelines and adjust playback speed using simple hand gestures detected via webcam.

## Features

- **Gesture Recognition**: Detects open palm, fist, thumbs up, and thumbs down gestures
- **Timeline Scrubbing**: Navigate through video by moving hand horizontally
- **Speed Control**: Adjust playback speed (0.5x to 3.0x) using thumbs up/down
- **Real-time Feedback**: Visual overlays showing current mode, position, and speed

## Requirements

- Python 3.9+ (Python 3.10+ recommended to avoid JAX compatibility issues)
- Webcam
- Operating System: macOS, Linux, or Windows

## Installation

Run the setup script to automatically create the virtual environment and install all dependencies:

```bash
chmod +x setup.sh
./setup.sh
```

The script will:
- Check your Python version
- Create a virtual environment
- Install all required dependencies
- Handle Python 3.9 compatibility automatically

**Important**: After running the setup script, you need to activate the virtual environment:

```bash
source venv/bin/activate
```

You'll know it's activated when you see `(venv)` at the beginning of your command prompt.

## How to Run

### Step 1: Activate Virtual Environment

Before running the application, activate the virtual environment:

```bash
source venv/bin/activate
```

### Step 2: Run the Application

**Basic Usage (Gesture Detection Only)**

Run the application without a video file to test gesture detection:

```bash
python src/main.py
```

This will:
- Open the webcam feed
- Display gesture detection overlays
- Allow you to test gestures (but no video playback)

### Run with Video File

To control video playback with gestures:

```bash
python src/main.py --video path/to/your/video.mp4
```

**Example:**
```bash
python src/main.py --video assets/test-vid.mp4
```

### Specify Camera Index

If you have multiple cameras, specify which one to use:

```bash
python src/main.py --video path/to/video.mp4 --camera 1
```

The default camera index is 0. If the default camera doesn't work, try `--camera 1` or `--camera 2`.

### Command Line Arguments

- `--video`: Path to video file (optional, but required for video playback)
- `--camera`: Camera index (default: 0)

## Gesture Controls

### Gesture Recognition

The system recognizes four gestures:

1. **Open Palm** → Enter scrubbing mode
   - Show your open palm to the camera
   - Hold for ~0.33 seconds (10 frames)
   - System enters scrubbing mode

2. **Fist** (while in scrubbing mode) → Confirm and seek to position
   - Make a fist while in scrubbing mode
   - Video will seek to the scrubbed position
   - Exits scrubbing mode

3. **Thumbs Up** → Increase playback speed by 0.5x
   - Show thumbs up gesture
   - Speed increases: 0.5x → 1.0x → 1.5x → 2.0x → 2.5x → 3.0x (max)

4. **Thumbs Down** → Decrease playback speed by 0.5x
   - Show thumbs down gesture
   - Speed decreases: 3.0x → 2.5x → 2.0x → 1.5x → 1.0x → 0.5x (min)

### Scrubbing Mode

When in scrubbing mode (after showing open palm):
- Move your hand horizontally to scrub through the video
- Moving right increases the target position
- Moving left decreases the target position
- A cyan progress bar shows the target scrubbing position
- Make a fist to confirm and seek to that position

## Keyboard Controls

While the application window is active (click on it to give it focus):

- **'q'** or **ESC**: Quit application
- **'p'**: Toggle play/pause video
- **'s'**: Start video playback
- **'h'**: Show help menu

**Note**: Make sure the "Hands-Free Media Control" window is active (click on it) for keyboard commands to work.

## User Interface

The application displays two windows:

1. **Camera Window** (top-left, 640×480)
   - Shows webcam feed with gesture overlays
   - Displays current gesture, speed, and progress bars
   - This is the main interaction window

2. **Video Window** (top-right, 640×480)
   - Shows video playback
   - Appears when a video file is loaded

### Visual Feedback

- **Gesture Indicator**: Shows currently detected gesture (white text)
- **Speed Display**: Shows playback speed when changed (yellow text, displayed for 2 seconds)
- **Video Progress Bar**: Green bar showing current video position
- **Scrubbing Bar**: Cyan bar showing target scrubbing position (only in scrubbing mode)
- **Mode Indicator**: "SCRUBBING MODE" text when active

## How It Works

1. **Hand Detection**: MediaPipe detects hand landmarks in real-time from webcam feed (21 points per hand)
2. **Gesture Classification**: Custom classifier recognizes gestures from hand landmarks using geometric analysis
3. **State Machine**: Application manages scrubbing mode and normal mode transitions
4. **Video Control**: OpenCV-based video display handles playback, speed, and position control
5. **Visual Feedback**: OpenCV overlays show current state, progress, and speed

## Project Structure

```
gesture_media_control/
├── src/
│   ├── main.py                 # Main application entry point
│   ├── video_display.py        # OpenCV-based video display
│   ├── hand_detector.py        # MediaPipe hand detection
│   ├── gesture_classifier.py   # Gesture recognition
│   ├── scrubbing_controller.py  # Timeline scrubbing logic
│   ├── speed_controller.py     # Speed adjustment logic
│   └── utils.py                # Utility functions
├── assets/
│   └── test-vid.mp4            # Sample video for testing
├── requirements.txt            # Python dependencies
├── setup.sh                   # Unified setup script (macOS/Linux)
└── README.md                  # This file
```



## System Requirements

### Hardware
- Webcam (640×480 or higher resolution)
- Modern multi-core processor
- 2GB+ RAM
- Display capable of showing two windows simultaneously

### Software
- Python 3.9+ (3.10+ recommended)
- OpenCV 4.8.0+
- MediaPipe 0.10.14
- NumPy 1.24.0+
- Operating System: macOS, Linux, or Windows

## Example Usage

### Example 1: Complete Setup and Run

```bash
# Step 1: Run setup script (creates venv and installs dependencies)
./setup.sh

# Step 2: Activate virtual environment
source venv/bin/activate

# Step 3: Run with sample video
python src/main.py --video assets/test-vid.mp4
```

### Example 2: Run After Initial Setup

```bash
# Activate virtual environment
source venv/bin/activate

# Run with sample video
python src/main.py --video assets/test-vid.mp4
```

### Example 3: Control Your Own Video

```bash
# Run with your video file
python src/main.py --video /path/to/your/video.mp4
```

### Example 4: Test Gesture Detection Only

```bash
# Run without video (gesture detection only)
python src/main.py
```

## Author

Parth Shah  
Stony Brook University  
Department of Computer Science

