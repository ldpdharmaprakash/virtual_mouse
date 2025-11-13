# 🖱️ AI Virtual Mouse with Voice and Face Authentication

## 📋 Overview

The AI Virtual Mouse is an advanced multi-modal system that enables touchless computer control through face authentication, voice commands, and hand gestures. This MCA final year project combines cutting-edge computer vision, speech recognition, and system automation technologies to provide a secure and intuitive human-computer interaction experience.

## ✨ Features

- **🔐 Face Authentication:** Secure biometric login using DeepFace and OpenCV
- **🎤 Voice Authentication:** Speaker verification for enhanced security
- **✋ Gesture Control:** Hand gesture-based virtual mouse using Mediapipe
- **🗣️ Voice Commands:** Natural language processing for system control
- **⚙️ System Control:** Application management, volume control, screenshots, and more
- **📊 Activity Logging:** Comprehensive access and command logging
- **🖥️ GUI Dashboard:** Real-time monitoring and control interface

## Project Structure

```
AI_Virtual_Mouse_Project/
│── main.py                     # Entry point (runs full system)
│
├── modules/                    # All core modules
│   ├── face_auth.py             # Face recognition & login
│   ├── voice_auth.py            # Voice authentication
│   ├── gesture_control.py       # Hand gesture + virtual mouse control
│   ├── voice_commands.py        # Voice command recognition + NLP
│   ├── system_control.py        # Executes system actions (apps, shortcuts, etc.)
│   ├── utils.py                 # Helper functions (logging, configs)
│
├── data/                       # Training data / models
│   ├── faces/                   # Store registered user faces
│   ├── voice_samples/           # Store registered user voice samples
│   ├── models/                  # Pretrained models (gesture CNN, face embeddings, etc.)
│
├── logs/                       # Access & system logs
│   ├── access_log.txt
│   ├── commands_log.txt
│
├── screenshots/                # Captured screenshots if user requests
│
├── config/                     # Configuration files
│   ├── settings.json            # Project settings (sensitivity, user list, etc.)
│
├── gui/                        # Optional GUI
│   ├── dashboard.py             # PyQt/Tkinter based live control dashboard
│
├── requirements.txt            # Required libraries
├── README.md                   # Project documentation
└── REPORT.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.9 or higher
- Webcam
- Microphone
- Windows/Linux/macOS

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AI_Virtual_Mouse_Project
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   **Note for Windows users:** If you encounter issues with `pyaudio`, install it using:
   ```bash
   pip install pipwin
   pipwin install pyaudio
   ```

3. **Configure settings (optional)**
   - Edit `config/settings.json` to adjust thresholds and parameters

### Usage

1. **Run the application**
   ```bash
   python main.py
   ```

2. **First-time setup**
   - Select option 1 to register a new user
   - Follow prompts for face and voice registration
   - Capture 1 face image and 3 voice samples

3. **Authentication & Control**
   - Select option 2 to authenticate and start the system
   - Complete face and voice authentication
   - Choose between gesture control or voice command mode

4. **Run without GUI (optional)**
   ```bash
   python main.py --no-gui
   ```

## 🎮 Controls

### Gesture Controls
- **Index finger up** → Move cursor
- **Index + Thumb close** → Left click
- **Middle + Thumb close** → Right click
- **Index + Middle up** → Scroll/Drag
- **Press 'q'** → Quit gesture mode
- **Press 'v'** → Switch to voice mode

### Voice Commands
- `"open [app]"` → Open application
- `"close [app]"` → Close application
- `"search [query]"` → Web search
- `"volume up/down"` → Adjust volume
- `"mute/unmute"` → Audio control
- `"take screenshot"` → Capture screen
- `"minimize/maximize"` → Window control
- `"help"` → Show all commands
- `"stop"` → Exit voice mode

## 📁 Data & Models

- **Face data:** Stored in `data/faces/[username]/`
- **Voice data:** Stored in `data/voice_samples/[username]/`
- **Voice embeddings:** Stored in `data/voice_samples/embeddings.pkl`

## 📝 Logging

All activities are logged in the `logs/` directory:
- System logs with timestamps
- User authentication events
- Command execution history

## 📸 Screenshots

Screenshots are automatically saved in `screenshots/` with timestamps.

## 🛠️ Technologies Used

- **OpenCV** - Computer vision and face detection
- **DeepFace** - Face recognition and authentication
- **Mediapipe** - Hand gesture detection and tracking
- **SpeechRecognition** - Voice command processing
- **pyttsx3** - Text-to-speech feedback
- **PyAutoGUI** - System automation and mouse control
- **Tkinter** - GUI dashboard
- **librosa** - Audio feature extraction

## 🐛 Troubleshooting

### Camera not working
- Ensure no other application is using the camera
- Check camera permissions in system settings

### Microphone issues
- Verify microphone is set as default recording device
- Test microphone in system sound settings

### Import errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- For TensorFlow issues, install compatible version for your system

### DeepFace not working
- The system will fallback to OpenCV face detection
- For full functionality, ensure TensorFlow is properly installed

## 📄 License

This project is developed as an MCA final year project for educational purposes.

## 👥 Contributors

[Add your name and details here]

## 📧 Contact

For questions or support, please contact [your email]
