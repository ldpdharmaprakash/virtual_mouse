# 🚀 Quick Start Guide

## AI Virtual Mouse - Get Started in 5 Minutes

### Step 1: Install Dependencies

```bash
cd AI_Virtual_Mouse_Project
pip install -r requirements.txt
```

**Windows users:** If `pyaudio` fails, run:
```bash
pip install pipwin
pipwin install pyaudio
```

### Step 2: Run the Application

```bash
python main.py
```

### Step 3: Register Your Profile

1. Select **Option 1** (Register New User)
2. Enter your username
3. **Face Registration:**
   - Position your face in the camera frame
   - Press **SPACE** to capture
   - Press **ESC** to cancel
4. **Voice Registration:**
   - Say: *"My voice is my password"*
   - Repeat 3 times when prompted
   - Press Enter before each recording

### Step 4: Authenticate & Start

1. Select **Option 2** (Authenticate & Start System)
2. **Face Authentication:**
   - Look at the camera
   - Wait for recognition (~2 seconds)
3. **Voice Authentication:**
   - Say: *"My voice is my password"*
   - Wait for verification

### Step 5: Control Your Computer

#### Gesture Mode (Default)
- **Move cursor:** Point with index finger
- **Left click:** Bring index finger and thumb together
- **Right click:** Bring middle finger and thumb together
- **Scroll:** Index + middle fingers up
- **Switch to voice:** Press **'v'** key
- **Quit:** Press **'q'** key

#### Voice Mode
Say commands like:
- *"open notepad"*
- *"volume up"*
- *"take screenshot"*
- *"search Python tutorials"*
- *"help"* (for all commands)
- *"stop"* (return to gesture mode)

---

## Testing Mode (Skip Authentication)

For quick testing without registration:

```bash
python main.py
```
Select **Option 3** (Start System - Testing)

---

## Troubleshooting

### Camera not working
```bash
# Test camera
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Error')"
```

### Microphone not working
- Check system settings → Sound → Input device
- Ensure microphone is not muted
- Grant microphone permissions to Python

### Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### TensorFlow/DeepFace issues
```bash
# Install CPU-only TensorFlow
pip install tensorflow-cpu==2.13.0
```

---

## Command Reference

### Voice Commands

| Command | Example | Action |
|---------|---------|--------|
| open [app] | "open chrome" | Opens application |
| close [app] | "close notepad" | Closes application |
| search [query] | "search AI tutorials" | Web search |
| volume up/down | "volume up" | Adjusts volume |
| mute/unmute | "mute" | Audio control |
| screenshot | "take screenshot" | Captures screen |
| minimize/maximize | "minimize" | Window control |
| help | "help" | Shows commands |

### Gesture Controls

| Gesture | Action |
|---------|--------|
| 👆 Index up | Move cursor |
| 👌 Index + Thumb | Left click |
| 🤌 Middle + Thumb | Right click |
| ✌️ Index + Middle | Scroll/Drag |

---

## Configuration

Edit `config/settings.json` to customize:

```json
{
  "face_auth": {
    "threshold": 0.6  // Lower = stricter (0.4-0.8)
  },
  "voice_auth": {
    "threshold": 0.7  // Lower = stricter (0.5-0.9)
  },
  "gesture_control": {
    "smoothing_factor": 0.5  // Higher = smoother (0.1-0.9)
  }
}
```

---

## Next Steps

1. **Customize gestures:** Adjust thresholds in settings
2. **Add more users:** Run registration for multiple users
3. **Explore GUI:** Run with GUI for visual feedback
4. **Check logs:** View activity in `logs/` directory
5. **Take screenshots:** Find them in `screenshots/` directory

---

## Support

- **Documentation:** See `README.md` for detailed info
- **Academic Report:** See `REPORT.md` for technical details
- **Issues:** Check troubleshooting section above

---

**Enjoy your AI Virtual Mouse! 🖱️✨**
