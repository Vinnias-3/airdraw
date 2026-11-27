# ✍️ AirDraw: Virtual Canvas

**AirDraw** is an interactive computer vision application that allows you to draw on your computer screen using nothing but your hand and a webcam. It tracks your hand movements in real-time and translates them into digital brush strokes.

## ✨ Features

*   **Real-Time Hand Tracking:** Utilizes Google's MediaPipe to detect 21 3D hand landmarks instantly.
*   **Gesture Controls:** Use specific finger configurations (like raising your index finger) to draw, and other gestures to clear the canvas or stop drawing.
*   **Smooth Drawing:** Mathematical smoothing applied to the tracking points prevents jagged lines.
*   **Zero Hardware Required:** Works entirely with your standard laptop webcam.

## 🛠️ Technologies Used

*   **Language:** Python
*   **Computer Vision:** OpenCV (`cv2`) for video capture and frame manipulation.
*   **Machine Learning:** MediaPipe for robust, low-latency hand tracking.
*   **Math:** NumPy for array manipulation.

## 🚀 How to Run

1. Clone the repository:
   ```bash
   git clone https://github.com/Vinnias-3/AirDraw.git
   cd AirDraw
(Optional but recommended) Create a virtual environment:

bash
python3 -m venv venv
source venv/bin/activate
Install the required libraries:

bash
pip install opencv-python mediapipe numpy
Run the application:

bash
python3 airdraw.py
A window will pop up showing your webcam feed. Hold up your hand and start drawing!

🧠 How it Works
The script uses the hand_landmarker.task model provided by MediaPipe to locate the tip of the index finger (Landmark #8). When the finger is raised (and the middle finger is down), OpenCV draws a continuous line between the previous coordinates and the current coordinates, creating a seamless drawing effect.
