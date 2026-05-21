# Air Draw

A real-time computer vision application that lets you draw on screen using hand gestures captured through your webcam. Built with MediaPipe and OpenCV.

---

## About

Air Draw processes the webcam feed frame by frame, detects the hand skeleton using MediaPipe's landmark model, and tracks the position of each fingertip. When only the index finger is raised, drawing mode activates. Closing the hand into a fist pauses the drawing. Face detection runs in parallel, drawing a bounding box around the user's face and displaying a confidence score.

The project is structured around four independent modules — hand tracking, face detection, canvas management, and the toolbar — each responsible for a single concern. The main loop ties them together and handles the rendering pipeline.

---

## Features

- Freehand air drawing with the index finger
- Pause drawing by making a fist
- Pen, eraser, rectangle, and circle tools
- Six color options selectable from the toolbar
- One-click canvas clear button
- Real-time face detection with bounding box
- FPS counter and live status display
- On-screen toolbar for tool and color selection

---

## Technologies

- Python 3.11
- OpenCV — image processing and camera management
- MediaPipe — hand landmark and face detection models
- NumPy — image matrix operations

---

## Installation

Clone the repository:

```bash
git clone https://github.com/meryemciftci/air-draw.git
cd air-draw
```

Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install opencv-python mediapipe==0.10.14 numpy
```

---

## Running

```bash
python main.py
```

The webcam opens automatically when the application starts.

---

## How to Use

When the application opens, a toolbar appears at the top of the screen. Point your index finger at a tool or color button to select it. A cooldown mechanism prevents accidental repeated clicks.

To draw, raise only your index finger and keep the others closed. To stop drawing, make a fist or move your hand out of frame. For shapes like rectangles and circles, hold your index finger up and drag from the starting point to the endpoint — the shape finalizes when you lower your finger.

Keyboard shortcuts:

| Key | Action           |
| --- | ---------------- |
| q   | Quit application |
| c   | Clear canvas     |

---

## Project Structure

```
air-draw/
├── main.py            # Main application loop
├── hand_tracker.py    # Hand detection and drawing mode logic
├── face_detector.py   # Face detection
├── canvas.py          # Drawing layer management
├── toolbar.py         # On-screen toolbar UI
└── utils.py           # FPS counter, cursor rendering, status display
```

---

## Technical Notes

The drawing system uses two separate layers. The camera feed and the drawing layer are kept apart and merged on each frame using a binary mask — only pixels where something has been drawn replace the camera feed, keeping the rest transparent. This approach avoids redrawing the entire frame from scratch and makes it straightforward to add or remove drawing elements independently.

The toolbar cooldown (0.8 seconds) prevents a single hover gesture from triggering multiple tool changes. Shape drawing uses a temporary layer snapshot so the shape preview updates smoothly on every frame without accumulating artifacts.
