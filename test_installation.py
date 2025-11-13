"""
Installation Test Script
Tests if all required dependencies are properly installed.
"""

import sys
from colorama import init, Fore, Style

init(autoreset=True)

def test_import(module_name, package_name=None):
    """Test if a module can be imported."""
    try:
        __import__(module_name)
        print(f"{Fore.GREEN}✓ {package_name or module_name}")
        return True
    except ImportError as e:
        print(f"{Fore.RED}✗ {package_name or module_name}: {str(e)}")
        return False

def main():
    print("\n" + "="*60)
    print(f"{Fore.CYAN}AI Virtual Mouse - Installation Test")
    print("="*60 + "\n")
    
    results = []
    
    print(f"{Fore.YELLOW}Testing Core Dependencies...")
    results.append(test_import("cv2", "opencv-python"))
    results.append(test_import("numpy"))
    results.append(test_import("PIL", "pillow"))
    
    print(f"\n{Fore.YELLOW}Testing Machine Learning Libraries...")
    results.append(test_import("mediapipe"))
    try:
        import tensorflow as tf
        print(f"{Fore.GREEN}✓ tensorflow (version: {tf.__version__})")
        results.append(True)
    except ImportError:
        print(f"{Fore.RED}✗ tensorflow")
        results.append(False)
    
    print(f"\n{Fore.YELLOW}Testing Audio Processing...")
    results.append(test_import("sounddevice"))
    results.append(test_import("soundfile"))
    results.append(test_import("librosa"))
    results.append(test_import("scipy"))
    
    print(f"\n{Fore.YELLOW}Testing Speech Recognition...")
    results.append(test_import("speech_recognition", "SpeechRecognition"))
    results.append(test_import("pyttsx3"))
    
    print(f"\n{Fore.YELLOW}Testing System Control...")
    results.append(test_import("pyautogui"))
    
    print(f"\n{Fore.YELLOW}Testing GUI...")
    results.append(test_import("tkinter"))
    
    print(f"\n{Fore.YELLOW}Testing Optional Dependencies...")
    deepface_available = test_import("deepface")
    results.append(deepface_available)
    
    # Summary
    print("\n" + "="*60)
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"{Fore.GREEN}✓ All tests passed! ({passed}/{total})")
        print(f"{Fore.GREEN}You're ready to run the AI Virtual Mouse!")
    else:
        print(f"{Fore.YELLOW}⚠ {passed}/{total} tests passed")
        print(f"{Fore.YELLOW}Some optional features may not work.")
        if not deepface_available:
            print(f"{Fore.YELLOW}Note: DeepFace not available. Face auth will use OpenCV fallback.")
    
    print("="*60 + "\n")
    
    # Test hardware
    print(f"{Fore.YELLOW}Testing Hardware...")
    
    # Test camera
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print(f"{Fore.GREEN}✓ Camera detected")
            cap.release()
        else:
            print(f"{Fore.RED}✗ Camera not accessible")
    except Exception as e:
        print(f"{Fore.RED}✗ Camera test failed: {str(e)}")
    
    # Test microphone
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        input_devices = [d for d in devices if d['max_input_channels'] > 0]
        if input_devices:
            print(f"{Fore.GREEN}✓ Microphone detected")
        else:
            print(f"{Fore.RED}✗ No microphone found")
    except Exception as e:
        print(f"{Fore.RED}✗ Microphone test failed: {str(e)}")
    
    print("\n" + "="*60)
    print(f"{Fore.CYAN}Next Steps:")
    print(f"  1. Run: python main.py")
    print(f"  2. Select Option 1 to register a new user")
    print(f"  3. Select Option 2 to authenticate and start")
    print("="*60 + "\n")

if __name__ == "__main__":
    # Try to import colorama, if not available use plain text
    try:
        from colorama import init, Fore, Style
        init(autoreset=True)
    except ImportError:
        # Fallback: no colors
        class Fore:
            GREEN = RED = YELLOW = CYAN = ""
        class Style:
            RESET_ALL = ""
    
    main()
