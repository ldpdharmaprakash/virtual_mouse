"""
Face Authentication Module
Handles face recognition and authentication using OpenCV and DeepFace.
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Tuple, Optional
import pickle
import os

try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
except ImportError:
    DEEPFACE_AVAILABLE = False
    print("Warning: DeepFace not installed. Face authentication will use basic OpenCV.")

from .utils import Logger, ensure_directory


class FaceAuthenticator:
    """Handles face recognition and authentication."""
    
    def __init__(self, data_dir: str = "data/faces", model_name: str = "Facenet", 
                 detector_backend: str = "opencv", threshold: float = 0.6):
        """
        Initialize face authenticator.
        
        Args:
            data_dir: Directory containing face images for authentication
            model_name: DeepFace model name (Facenet, VGG-Face, OpenFace, etc.)
            detector_backend: Face detector backend (opencv, ssd, dlib, mtcnn, retinaface)
            threshold: Similarity threshold for authentication
        """
        self.data_dir = ensure_directory(data_dir)
        self.model_name = model_name
        self.detector_backend = detector_backend
        self.threshold = threshold
        self.logger = Logger("face_auth")
        
        # Load face cascade for OpenCV fallback
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Store registered users
        self.registered_users = self._load_registered_users()
        
        self.logger.info(f"Face Authenticator initialized with model: {model_name}")
    
    def _load_registered_users(self) -> dict:
        """Load registered users from data directory."""
        users = {}
        if self.data_dir.exists():
            for user_dir in self.data_dir.iterdir():
                if user_dir.is_dir():
                    users[user_dir.name] = str(user_dir)
        
        self.logger.info(f"Loaded {len(users)} registered users")
        return users
    
    def register_user(self, username: str, image_path: str = None, 
                     capture_from_camera: bool = False) -> bool:
        """
        Register a new user for face authentication.
        
        Args:
            username: Username to register
            image_path: Path to user's face image
            capture_from_camera: Capture face from camera if True
            
        Returns:
            True if registration successful, False otherwise
        """
        try:
            user_dir = self.data_dir / username
            user_dir.mkdir(exist_ok=True)
            
            if capture_from_camera:
                self.logger.info(f"Capturing face for user: {username}")
                image = self._capture_face_from_camera()
                if image is not None:
                    save_path = user_dir / f"{username}_1.jpg"
                    cv2.imwrite(str(save_path), image)
                    self.logger.info(f"Face captured and saved: {save_path}")
                else:
                    self.logger.error("Failed to capture face from camera")
                    return False
            
            elif image_path:
                # Copy image to user directory
                import shutil
                save_path = user_dir / f"{username}_1.jpg"
                shutil.copy(image_path, save_path)
                self.logger.info(f"Face image saved: {save_path}")
            
            else:
                self.logger.error("Either image_path or capture_from_camera must be provided")
                return False
            
            # Reload registered users
            self.registered_users = self._load_registered_users()
            return True
            
        except Exception as e:
            self.logger.error(f"Error registering user: {str(e)}")
            return False
    
    def _capture_face_from_camera(self) -> Optional[np.ndarray]:
        """Capture face image from camera."""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            self.logger.error("Cannot open camera")
            return None
        
        print("Position your face in the frame. Press SPACE to capture, ESC to cancel.")
        
        captured_image = None
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Detect faces
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            # Draw rectangles around faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, "Face Detected", (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            cv2.imshow('Capture Face - Press SPACE to capture', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 32:  # SPACE key
                if len(faces) > 0:
                    captured_image = frame.copy()
                    print("Face captured successfully!")
                    break
                else:
                    print("No face detected. Please try again.")
            elif key == 27:  # ESC key
                print("Capture cancelled.")
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        return captured_image
    
    def authenticate(self, frame: np.ndarray) -> Tuple[bool, Optional[str], float]:
        """
        Authenticate user from frame.
        
        Args:
            frame: Input frame from camera
            
        Returns:
            Tuple of (authenticated, username, confidence)
        """
        if not DEEPFACE_AVAILABLE:
            return self._authenticate_opencv(frame)
        
        try:
            # Save frame temporarily
            temp_path = "temp_face.jpg"
            cv2.imwrite(temp_path, frame)
            
            best_match = None
            best_distance = float('inf')
            
            # Compare with all registered users
            for username, user_dir in self.registered_users.items():
                user_path = Path(user_dir)
                for img_file in user_path.glob("*.jpg"):
                    try:
                        result = DeepFace.verify(
                            temp_path, 
                            str(img_file),
                            model_name=self.model_name,
                            detector_backend=self.detector_backend,
                            enforce_detection=False
                        )
                        
                        distance = result['distance']
                        if distance < best_distance:
                            best_distance = distance
                            best_match = username
                    
                    except Exception as e:
                        continue
            
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            if best_match and best_distance < self.threshold:
                confidence = 1 - (best_distance / self.threshold)
                self.logger.info(f"User authenticated: {best_match} (confidence: {confidence:.2f})")
                return True, best_match, confidence
            else:
                return False, None, 0.0
        
        except Exception as e:
            self.logger.error(f"Authentication error: {str(e)}")
            return False, None, 0.0
    
    def _authenticate_opencv(self, frame: np.ndarray) -> Tuple[bool, Optional[str], float]:
        """Fallback authentication using OpenCV (basic face detection)."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) > 0:
            # Simple detection - just check if face exists
            # In production, you'd use face recognition here
            self.logger.info("Face detected (OpenCV mode)")
            return True, "unknown_user", 0.5
        
        return False, None, 0.0
    
    def detect_face(self, frame: np.ndarray) -> list:
        """
        Detect faces in frame.
        
        Args:
            frame: Input frame
            
        Returns:
            List of face bounding boxes [(x, y, w, h), ...]
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        return faces.tolist() if len(faces) > 0 else []
