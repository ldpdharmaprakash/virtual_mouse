"""
AI Virtual Mouse with Voice and Face Authentication
Main Application Entry Point

MCA Final Year Project
"""

import cv2
import sys
import threading
import time
from pathlib import Path

# Add modules to path
sys.path.append(str(Path(__file__).parent))

from modules.face_auth import FaceAuthenticator
from modules.voice_auth import VoiceAuthenticator
from modules.gesture_control import GestureController
from modules.voice_commands import VoiceCommandProcessor
from modules.system_control import SystemController
from modules.utils import Logger, ConfigManager, ensure_directory

from gui.dashboard import Dashboard


class AIVirtualMouse:
    """Main application class for AI Virtual Mouse system."""
    
    def __init__(self, use_gui: bool = True):
        """
        Initialize AI Virtual Mouse system.
        
        Args:
            use_gui: Whether to use GUI dashboard
        """
        print("=" * 60)
        print("🖱️  AI VIRTUAL MOUSE SYSTEM")
        print("   With Voice & Face Authentication")
        print("=" * 60)
        print()
        
        # Initialize logger
        self.logger = Logger("main")
        self.logger.info("Initializing AI Virtual Mouse System")
        
        # Load configuration
        self.config = ConfigManager()
        
        # Create necessary directories
        ensure_directory("data/faces")
        ensure_directory("data/voice_samples")
        ensure_directory("data/models")
        ensure_directory("logs")
        ensure_directory("screenshots")
        
        # Initialize components
        self.face_auth = None
        self.voice_auth = None
        self.gesture_controller = None
        self.voice_commands = None
        self.system_controller = None
        
        # State variables
        self.authenticated = False
        self.current_user = None
        self.running = False
        self.mode = "idle"  # idle, gesture, voice
        
        # GUI
        self.use_gui = use_gui
        self.dashboard = None
        
        # Camera
        self.camera = None
        
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize all system components."""
        try:
            print("📦 Initializing components...")
            
            # Face authentication
            print("  ├─ Face Authentication...")
            self.face_auth = FaceAuthenticator(
                data_dir=self.config.get('system.data_dir', 'data') + '/faces',
                model_name=self.config.get('face_auth.model', 'Facenet'),
                detector_backend=self.config.get('face_auth.detector_backend', 'opencv'),
                threshold=self.config.get('face_auth.threshold', 0.6)
            )
            
            # Voice authentication
            print("  ├─ Voice Authentication...")
            self.voice_auth = VoiceAuthenticator(
                data_dir=self.config.get('system.data_dir', 'data') + '/voice_samples',
                sample_rate=self.config.get('voice_auth.sample_rate', 16000),
                threshold=self.config.get('voice_auth.threshold', 0.7)
            )
            
            # Gesture control
            print("  ├─ Gesture Control...")
            self.gesture_controller = GestureController(
                min_detection_confidence=self.config.get('gesture_control.min_detection_confidence', 0.7),
                min_tracking_confidence=self.config.get('gesture_control.min_tracking_confidence', 0.5),
                smoothing_factor=self.config.get('gesture_control.smoothing_factor', 0.5)
            )
            
            # Voice commands
            print("  ├─ Voice Commands...")
            self.voice_commands = VoiceCommandProcessor(
                language=self.config.get('voice_commands.language', 'en-US'),
                timeout=self.config.get('voice_commands.timeout', 5)
            )
            
            # System control
            print("  ├─ System Control...")
            self.system_controller = SystemController(
                screenshot_dir=self.config.get('system.screenshot_dir', 'screenshots')
            )
            
            print("  └─ ✓ All components initialized")
            print()
            
            self.logger.info("All components initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Component initialization error: {str(e)}")
            print(f"❌ Error: {str(e)}")
            raise
    
    def setup_new_user(self):
        """Setup a new user with face and voice registration."""
        print("\n" + "=" * 60)
        print("👤 NEW USER REGISTRATION")
        print("=" * 60)
        
        username = input("\nEnter username: ").strip()
        
        if not username:
            print("❌ Invalid username")
            return False
        
        print(f"\n📸 Registering face for {username}...")
        face_success = self.face_auth.register_user(username, capture_from_camera=True)
        
        if not face_success:
            print("❌ Face registration failed")
            return False
        
        print(f"\n🎤 Registering voice for {username}...")
        voice_success = self.voice_auth.register_user(username, num_samples=3)
        
        if not voice_success:
            print("❌ Voice registration failed")
            return False
        
        print(f"\n✓ User {username} registered successfully!")
        self.logger.info(f"New user registered: {username}")
        
        return True
    
    def authenticate_user(self) -> bool:
        """Authenticate user using face and voice."""
        print("\n" + "=" * 60)
        print("🔐 USER AUTHENTICATION")
        print("=" * 60)
        
        # Face authentication
        print("\n📸 Face Authentication...")
        print("Position your face in front of the camera...")
        
        self.camera = cv2.VideoCapture(0)
        
        if not self.camera.isOpened():
            print("❌ Cannot open camera")
            return False
        
        authenticated = False
        attempts = 0
        max_attempts = 10
        
        while attempts < max_attempts and not authenticated:
            ret, frame = self.camera.read()
            
            if not ret:
                break
            
            # Show frame
            cv2.imshow('Face Authentication', frame)
            
            # Authenticate
            auth_result, username, confidence = self.face_auth.authenticate(frame)
            
            if auth_result:
                print(f"✓ Face authenticated: {username} (confidence: {confidence:.2f})")
                self.current_user = username
                authenticated = True
                break
            
            attempts += 1
            
            if cv2.waitKey(1) & 0xFF == 27:  # ESC
                break
        
        cv2.destroyAllWindows()
        
        if not authenticated:
            print("❌ Face authentication failed")
            self.camera.release()
            return False
        
        # Voice authentication
        print(f"\n🎤 Voice Authentication for {self.current_user}...")
        voice_verified, confidence = self.voice_auth.verify_user(self.current_user)
        
        if voice_verified:
            print(f"✓ Voice authenticated (confidence: {confidence:.2f})")
            self.authenticated = True
            self.logger.info(f"User authenticated: {self.current_user}")
            print(f"\n✅ Welcome, {self.current_user}!")
            return True
        else:
            print("❌ Voice authentication failed")
            self.camera.release()
            return False
    
    def run_gesture_mode(self):
        """Run gesture control mode."""
        print("\n" + "=" * 60)
        print("✋ GESTURE CONTROL MODE")
        print("=" * 60)
        print("\nGesture Controls:")
        print("  • Index finger up → Move cursor")
        print("  • Index + Thumb close → Left click")
        print("  • Middle + Thumb close → Right click")
        print("  • Index + Middle up → Scroll/Drag")
        print("  • Press 'q' to quit, 'v' for voice mode")
        print()
        
        self.mode = "gesture"
        
        if self.dashboard:
            self.dashboard.update_mode("Gesture Control")
        
        while self.running:
            ret, frame = self.camera.read()
            
            if not ret:
                break
            
            # Process frame
            annotated_frame, gesture = self.gesture_controller.process_frame(frame)
            
            # Update dashboard
            if self.dashboard:
                self.dashboard.update_video_frame(annotated_frame)
                if gesture:
                    self.dashboard.update_gesture(gesture.name)
            
            # Show frame
            if not self.use_gui:
                cv2.imshow('Gesture Control', annotated_frame)
            
            # Handle key press
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                self.running = False
                break
            elif key == ord('v'):
                self.mode = "voice"
                break
        
        if not self.use_gui:
            cv2.destroyAllWindows()
    
    def run_voice_mode(self):
        """Run voice command mode."""
        print("\n" + "=" * 60)
        print("🎤 VOICE COMMAND MODE")
        print("=" * 60)
        print("\nListening for voice commands...")
        print("Say 'help' for available commands")
        print("Say 'stop' to exit voice mode")
        print()
        
        self.mode = "voice"
        
        if self.dashboard:
            self.dashboard.update_mode("Voice Command")
        
        while self.running and self.mode == "voice":
            # Get voice command
            command_type, argument = self.voice_commands.get_command()
            
            if self.dashboard:
                self.dashboard.update_voice_status(f"Command: {command_type}")
            
            if not command_type:
                continue
            
            # Process command
            self._process_voice_command(command_type, argument)
            
            if command_type == 'stop':
                self.mode = "gesture"
                break
    
    def _process_voice_command(self, command_type: str, argument: str = None):
        """Process voice command."""
        self.logger.info(f"Processing command: {command_type} {argument or ''}")
        
        if self.dashboard:
            self.dashboard.log_message(f"Command: {command_type} {argument or ''}")
        
        try:
            if command_type == 'open':
                if argument:
                    success = self.system_controller.open_application(argument)
                    if success:
                        self.voice_commands.speak(f"Opening {argument}")
                    else:
                        self.voice_commands.speak(f"Could not open {argument}")
            
            elif command_type == 'close':
                if argument:
                    success = self.system_controller.close_application(argument)
                    if success:
                        self.voice_commands.speak(f"Closing {argument}")
            
            elif command_type == 'search':
                if argument:
                    self.system_controller.search_web(argument)
                    self.voice_commands.speak(f"Searching for {argument}")
            
            elif command_type == 'volume_up':
                self.system_controller.volume_up()
                self.voice_commands.speak("Volume increased")
            
            elif command_type == 'volume_down':
                self.system_controller.volume_down()
                self.voice_commands.speak("Volume decreased")
            
            elif command_type == 'mute':
                self.system_controller.mute()
                self.voice_commands.speak("Audio muted")
            
            elif command_type == 'unmute':
                self.system_controller.unmute()
                self.voice_commands.speak("Audio unmuted")
            
            elif command_type == 'screenshot':
                filepath = self.system_controller.take_screenshot()
                if filepath:
                    self.voice_commands.speak("Screenshot taken")
            
            elif command_type == 'minimize':
                self.system_controller.minimize_window()
                self.voice_commands.speak("Window minimized")
            
            elif command_type == 'maximize':
                self.system_controller.maximize_window()
                self.voice_commands.speak("Window maximized")
            
            elif command_type == 'help':
                self.voice_commands.provide_help()
            
            elif command_type == 'shutdown':
                if self.voice_commands.confirm_action("shutdown the system"):
                    self.system_controller.shutdown()
            
            elif command_type == 'restart':
                if self.voice_commands.confirm_action("restart the system"):
                    self.system_controller.restart()
            
            elif command_type == 'sleep':
                self.system_controller.sleep()
                self.voice_commands.speak("Putting system to sleep")
            
            elif command_type == 'lock':
                self.system_controller.lock_system()
                self.voice_commands.speak("Locking system")
            
            else:
                self.voice_commands.speak("Command not recognized")
        
        except Exception as e:
            self.logger.error(f"Command processing error: {str(e)}")
            self.voice_commands.speak("An error occurred")
    
    def run_with_gui(self):
        """Run application with GUI."""
        # Create dashboard
        self.dashboard = Dashboard()
        
        # Set callbacks
        self.dashboard.set_start_callback(self.start_system)
        self.dashboard.set_stop_callback(self.stop_system)
        self.dashboard.set_voice_callback(self.activate_voice_mode)
        
        # Update user info
        if self.authenticated:
            self.dashboard.update_user(self.current_user)
        
        # Run dashboard
        self.dashboard.run()
    
    def start_system(self):
        """Start the system (called from GUI)."""
        self.running = True
        
        # Start gesture control in separate thread
        gesture_thread = threading.Thread(target=self.run_gesture_mode, daemon=True)
        gesture_thread.start()
    
    def stop_system(self):
        """Stop the system (called from GUI)."""
        self.running = False
        self.mode = "idle"
        
        if self.dashboard:
            self.dashboard.update_mode("Idle")
    
    def activate_voice_mode(self):
        """Activate voice mode (called from GUI)."""
        if self.running:
            voice_thread = threading.Thread(target=self.run_voice_mode, daemon=True)
            voice_thread.start()
    
    def run(self):
        """Run the main application."""
        try:
            # Main menu
            while True:
                print("\n" + "=" * 60)
                print("MAIN MENU")
                print("=" * 60)
                print("1. Register New User")
                print("2. Authenticate & Start System")
                print("3. Start System (Skip Authentication - Testing)")
                print("4. Exit")
                print()
                
                choice = input("Enter choice (1-4): ").strip()
                
                if choice == '1':
                    self.setup_new_user()
                
                elif choice == '2':
                    if self.authenticate_user():
                        self.running = True
                        
                        if self.use_gui:
                            self.run_with_gui()
                        else:
                            self.run_gesture_mode()
                
                elif choice == '3':
                    print("\n⚠️  Running in test mode (no authentication)")
                    self.authenticated = True
                    self.current_user = "test_user"
                    self.running = True
                    
                    if not self.camera or not self.camera.isOpened():
                        self.camera = cv2.VideoCapture(0)
                    
                    if self.use_gui:
                        self.run_with_gui()
                    else:
                        self.run_gesture_mode()
                
                elif choice == '4':
                    print("\n👋 Goodbye!")
                    break
                
                else:
                    print("❌ Invalid choice")
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Cleanup resources."""
        print("\n🧹 Cleaning up...")
        
        self.running = False
        
        if self.camera:
            self.camera.release()
        
        if self.gesture_controller:
            self.gesture_controller.cleanup()
        
        if self.voice_commands:
            self.voice_commands.cleanup()
        
        cv2.destroyAllWindows()
        
        self.logger.info("Application terminated")
        print("✓ Cleanup complete")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Virtual Mouse System')
    parser.add_argument('--no-gui', action='store_true', help='Run without GUI')
    
    args = parser.parse_args()
    
    app = AIVirtualMouse(use_gui=not args.no_gui)
    app.run()


if __name__ == "__main__":
    main()
