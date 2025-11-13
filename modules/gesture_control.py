"""
Gesture Control Module
Handles hand gesture detection and virtual mouse control using Mediapipe.
"""

import cv2
import numpy as np
import pyautogui
from typing import Tuple, Optional, List
from enum import Enum

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    print("Warning: Mediapipe not installed. Gesture control unavailable.")

from .utils import Logger


class GestureType(Enum):
    """Enumeration of recognized gestures."""
    NONE = 0
    MOVE = 1
    LEFT_CLICK = 2
    RIGHT_CLICK = 3
    DOUBLE_CLICK = 4
    SCROLL_UP = 5
    SCROLL_DOWN = 6
    DRAG = 7


class GestureController:
    """Handles hand gesture detection and mouse control."""
    
    def __init__(self, min_detection_confidence: float = 0.7,
                 min_tracking_confidence: float = 0.5,
                 smoothing_factor: float = 0.5):
        """
        Initialize gesture controller.
        
        Args:
            min_detection_confidence: Minimum confidence for hand detection
            min_tracking_confidence: Minimum confidence for hand tracking
            smoothing_factor: Smoothing factor for cursor movement (0-1)
        """
        self.logger = Logger("gesture_control")
        
        if not MEDIAPIPE_AVAILABLE:
            self.logger.error("Mediapipe not available")
            self.hands = None
            return
        
        # Initialize Mediapipe Hands
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        
        # Screen dimensions
        self.screen_width, self.screen_height = pyautogui.size()
        
        # Smoothing
        self.smoothing_factor = smoothing_factor
        self.prev_x, self.prev_y = 0, 0
        
        # Gesture state
        self.is_clicking = False
        self.is_dragging = False
        
        # PyAutoGUI settings
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0.01
        
        self.logger.info("Gesture Controller initialized")
    
    def get_hand_landmarks(self, frame: np.ndarray) -> Optional[list]:
        """
        Get hand landmarks from frame.
        
        Args:
            frame: Input frame
            
        Returns:
            List of hand landmarks or None
        """
        if self.hands is None:
            return None
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process frame
        results = self.hands.process(rgb_frame)
        
        if results.multi_hand_landmarks:
            return results.multi_hand_landmarks[0]
        
        return None
    
    def get_finger_positions(self, landmarks, frame_shape: Tuple[int, int]) -> dict:
        """
        Get positions of key finger landmarks.
        
        Args:
            landmarks: Hand landmarks
            frame_shape: Frame shape (height, width)
            
        Returns:
            Dictionary of finger positions
        """
        h, w = frame_shape
        
        # Key landmarks
        thumb_tip = landmarks.landmark[4]
        index_tip = landmarks.landmark[8]
        middle_tip = landmarks.landmark[12]
        ring_tip = landmarks.landmark[16]
        pinky_tip = landmarks.landmark[20]
        
        index_mcp = landmarks.landmark[5]
        
        positions = {
            'thumb': (int(thumb_tip.x * w), int(thumb_tip.y * h)),
            'index': (int(index_tip.x * w), int(index_tip.y * h)),
            'middle': (int(middle_tip.x * w), int(middle_tip.y * h)),
            'ring': (int(ring_tip.x * w), int(ring_tip.y * h)),
            'pinky': (int(pinky_tip.x * w), int(pinky_tip.y * h)),
            'index_mcp': (int(index_mcp.x * w), int(index_mcp.y * h))
        }
        
        return positions
    
    def calculate_distance(self, point1: Tuple[int, int], 
                          point2: Tuple[int, int]) -> float:
        """Calculate Euclidean distance between two points."""
        return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def is_finger_up(self, landmarks, finger_tip_id: int, finger_pip_id: int) -> bool:
        """Check if a finger is up."""
        tip = landmarks.landmark[finger_tip_id]
        pip = landmarks.landmark[finger_pip_id]
        return tip.y < pip.y
    
    def detect_gesture(self, landmarks, frame_shape: Tuple[int, int]) -> GestureType:
        """
        Detect gesture from hand landmarks.
        
        Args:
            landmarks: Hand landmarks
            frame_shape: Frame shape
            
        Returns:
            Detected gesture type
        """
        positions = self.get_finger_positions(landmarks, frame_shape)
        
        # Check which fingers are up
        index_up = self.is_finger_up(landmarks, 8, 6)
        middle_up = self.is_finger_up(landmarks, 12, 10)
        ring_up = self.is_finger_up(landmarks, 16, 14)
        pinky_up = self.is_finger_up(landmarks, 20, 18)
        
        # Calculate distances
        thumb_index_dist = self.calculate_distance(positions['thumb'], positions['index'])
        thumb_middle_dist = self.calculate_distance(positions['thumb'], positions['middle'])
        
        # Gesture recognition logic
        if index_up and not middle_up and not ring_up and not pinky_up:
            # Only index finger up - Move cursor
            return GestureType.MOVE
        
        elif index_up and middle_up and not ring_up and not pinky_up:
            # Index and middle up - Scroll or drag
            if thumb_index_dist < 40:
                return GestureType.DRAG
            else:
                return GestureType.SCROLL_UP
        
        elif index_up and thumb_index_dist < 40:
            # Index finger and thumb close - Left click
            return GestureType.LEFT_CLICK
        
        elif middle_up and thumb_middle_dist < 40:
            # Middle finger and thumb close - Right click
            return GestureType.RIGHT_CLICK
        
        elif index_up and middle_up and ring_up and not pinky_up:
            # Three fingers up - Scroll down
            return GestureType.SCROLL_DOWN
        
        else:
            return GestureType.NONE
    
    def move_cursor(self, x: int, y: int, frame_shape: Tuple[int, int]):
        """
        Move cursor with smoothing.
        
        Args:
            x, y: Target position in frame coordinates
            frame_shape: Frame shape (height, width)
        """
        frame_h, frame_w = frame_shape
        
        # Map to screen coordinates (with margin)
        margin = 100
        screen_x = np.interp(x, [margin, frame_w - margin], [0, self.screen_width])
        screen_y = np.interp(y, [margin, frame_h - margin], [0, self.screen_height])
        
        # Apply smoothing
        smooth_x = self.prev_x + (screen_x - self.prev_x) * self.smoothing_factor
        smooth_y = self.prev_y + (screen_y - self.prev_y) * self.smoothing_factor
        
        # Move cursor
        try:
            pyautogui.moveTo(smooth_x, smooth_y)
            self.prev_x, self.prev_y = smooth_x, smooth_y
        except Exception as e:
            self.logger.error(f"Cursor move error: {str(e)}")
    
    def perform_action(self, gesture: GestureType):
        """
        Perform action based on detected gesture.
        
        Args:
            gesture: Detected gesture type
        """
        try:
            if gesture == GestureType.LEFT_CLICK:
                if not self.is_clicking:
                    pyautogui.click()
                    self.is_clicking = True
                    self.logger.debug("Left click performed")
            
            elif gesture == GestureType.RIGHT_CLICK:
                if not self.is_clicking:
                    pyautogui.rightClick()
                    self.is_clicking = True
                    self.logger.debug("Right click performed")
            
            elif gesture == GestureType.DOUBLE_CLICK:
                if not self.is_clicking:
                    pyautogui.doubleClick()
                    self.is_clicking = True
                    self.logger.debug("Double click performed")
            
            elif gesture == GestureType.SCROLL_UP:
                pyautogui.scroll(10)
                self.logger.debug("Scroll up")
            
            elif gesture == GestureType.SCROLL_DOWN:
                pyautogui.scroll(-10)
                self.logger.debug("Scroll down")
            
            elif gesture == GestureType.DRAG:
                if not self.is_dragging:
                    pyautogui.mouseDown()
                    self.is_dragging = True
                    self.logger.debug("Drag started")
            
            else:
                # Reset states
                if self.is_clicking:
                    self.is_clicking = False
                if self.is_dragging:
                    pyautogui.mouseUp()
                    self.is_dragging = False
                    self.logger.debug("Drag ended")
        
        except Exception as e:
            self.logger.error(f"Action error: {str(e)}")
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Optional[GestureType]]:
        """
        Process frame and control mouse.
        
        Args:
            frame: Input frame
            
        Returns:
            Tuple of (annotated frame, detected gesture)
        """
        if self.hands is None:
            return frame, None
        
        landmarks = self.get_hand_landmarks(frame)
        
        if landmarks is None:
            return frame, None
        
        # Draw landmarks
        self.mp_drawing.draw_landmarks(
            frame, landmarks, self.mp_hands.HAND_CONNECTIONS
        )
        
        # Get frame shape
        frame_shape = frame.shape[:2]
        
        # Detect gesture
        gesture = self.detect_gesture(landmarks, frame_shape)
        
        # Get finger positions
        positions = self.get_finger_positions(landmarks, frame_shape)
        
        # Move cursor if index finger is up
        if gesture in [GestureType.MOVE, GestureType.LEFT_CLICK, 
                      GestureType.RIGHT_CLICK, GestureType.DRAG]:
            self.move_cursor(positions['index'][0], positions['index'][1], frame_shape)
        
        # Perform action
        self.perform_action(gesture)
        
        # Display gesture name
        cv2.putText(frame, f"Gesture: {gesture.name}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        return frame, gesture
    
    def cleanup(self):
        """Release resources."""
        if self.hands:
            self.hands.close()
        self.logger.info("Gesture Controller cleaned up")
