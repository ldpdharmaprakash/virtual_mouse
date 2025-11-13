"""
Dashboard GUI Module
Provides a graphical interface for the AI Virtual Mouse system.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import cv2
from PIL import Image, ImageTk
import threading
from datetime import datetime
from typing import Optional

from modules.utils import Logger


class Dashboard:
    """Main dashboard GUI for AI Virtual Mouse."""
    
    def __init__(self, title: str = "AI Virtual Mouse Dashboard"):
        """
        Initialize dashboard.
        
        Args:
            title: Window title
        """
        self.logger = Logger("dashboard")
        
        # Create main window
        self.root = tk.Tk()
        self.root.title(title)
        self.root.geometry("1200x800")
        self.root.configure(bg='#2c3e50')
        
        # Variables
        self.authenticated_user = tk.StringVar(value="Not Authenticated")
        self.current_mode = tk.StringVar(value="Idle")
        self.gesture_status = tk.StringVar(value="No Gesture")
        self.voice_status = tk.StringVar(value="Not Listening")
        
        # Video frame
        self.video_frame = None
        self.video_running = False
        
        # Setup UI
        self._setup_ui()
        
        self.logger.info("Dashboard initialized")
    
    def _setup_ui(self):
        """Setup UI components."""
        # Title
        title_frame = tk.Frame(self.root, bg='#34495e', height=80)
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="🖱️ AI Virtual Mouse with Voice & Face Authentication",
            font=('Arial', 20, 'bold'),
            bg='#34495e',
            fg='white'
        )
        title_label.pack(expand=True)
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#2c3e50')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left panel - Video feed
        left_panel = tk.Frame(content_frame, bg='#34495e', width=640)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        video_label = tk.Label(
            left_panel,
            text="📹 Live Camera Feed",
            font=('Arial', 14, 'bold'),
            bg='#34495e',
            fg='white'
        )
        video_label.pack(pady=10)
        
        self.video_label = tk.Label(left_panel, bg='black')
        self.video_label.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Right panel - Status and controls
        right_panel = tk.Frame(content_frame, bg='#34495e', width=500)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=5)
        
        # Status section
        status_frame = tk.LabelFrame(
            right_panel,
            text="📊 System Status",
            font=('Arial', 12, 'bold'),
            bg='#34495e',
            fg='white',
            padx=10,
            pady=10
        )
        status_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # User status
        tk.Label(
            status_frame,
            text="👤 User:",
            font=('Arial', 10, 'bold'),
            bg='#34495e',
            fg='white'
        ).grid(row=0, column=0, sticky='w', pady=5)
        
        tk.Label(
            status_frame,
            textvariable=self.authenticated_user,
            font=('Arial', 10),
            bg='#34495e',
            fg='#3498db'
        ).grid(row=0, column=1, sticky='w', pady=5)
        
        # Mode status
        tk.Label(
            status_frame,
            text="🎯 Mode:",
            font=('Arial', 10, 'bold'),
            bg='#34495e',
            fg='white'
        ).grid(row=1, column=0, sticky='w', pady=5)
        
        tk.Label(
            status_frame,
            textvariable=self.current_mode,
            font=('Arial', 10),
            bg='#34495e',
            fg='#2ecc71'
        ).grid(row=1, column=1, sticky='w', pady=5)
        
        # Gesture status
        tk.Label(
            status_frame,
            text="✋ Gesture:",
            font=('Arial', 10, 'bold'),
            bg='#34495e',
            fg='white'
        ).grid(row=2, column=0, sticky='w', pady=5)
        
        tk.Label(
            status_frame,
            textvariable=self.gesture_status,
            font=('Arial', 10),
            bg='#34495e',
            fg='#e74c3c'
        ).grid(row=2, column=1, sticky='w', pady=5)
        
        # Voice status
        tk.Label(
            status_frame,
            text="🎤 Voice:",
            font=('Arial', 10, 'bold'),
            bg='#34495e',
            fg='white'
        ).grid(row=3, column=0, sticky='w', pady=5)
        
        tk.Label(
            status_frame,
            textvariable=self.voice_status,
            font=('Arial', 10),
            bg='#34495e',
            fg='#f39c12'
        ).grid(row=3, column=1, sticky='w', pady=5)
        
        # Control buttons
        control_frame = tk.LabelFrame(
            right_panel,
            text="🎮 Controls",
            font=('Arial', 12, 'bold'),
            bg='#34495e',
            fg='white',
            padx=10,
            pady=10
        )
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.start_button = tk.Button(
            control_frame,
            text="▶️ Start System",
            font=('Arial', 11, 'bold'),
            bg='#27ae60',
            fg='white',
            command=self.on_start,
            width=20,
            height=2
        )
        self.start_button.pack(pady=5)
        
        self.stop_button = tk.Button(
            control_frame,
            text="⏹️ Stop System",
            font=('Arial', 11, 'bold'),
            bg='#e74c3c',
            fg='white',
            command=self.on_stop,
            width=20,
            height=2,
            state=tk.DISABLED
        )
        self.stop_button.pack(pady=5)
        
        self.voice_button = tk.Button(
            control_frame,
            text="🎤 Voice Command",
            font=('Arial', 11, 'bold'),
            bg='#3498db',
            fg='white',
            command=self.on_voice_command,
            width=20,
            height=2
        )
        self.voice_button.pack(pady=5)
        
        # Log section
        log_frame = tk.LabelFrame(
            right_panel,
            text="📝 Activity Log",
            font=('Arial', 12, 'bold'),
            bg='#34495e',
            fg='white',
            padx=10,
            pady=10
        )
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            font=('Courier', 9),
            bg='#1c2833',
            fg='#ecf0f1',
            height=15
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        status_bar = tk.Frame(self.root, bg='#34495e', height=30)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(
            status_bar,
            text="Ready",
            font=('Arial', 9),
            bg='#34495e',
            fg='white',
            anchor='w'
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        time_label = tk.Label(
            status_bar,
            text=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            font=('Arial', 9),
            bg='#34495e',
            fg='white',
            anchor='e'
        )
        time_label.pack(side=tk.RIGHT, padx=10)
        
        # Update time periodically
        self._update_time(time_label)
    
    def _update_time(self, label):
        """Update time label."""
        label.config(text=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        self.root.after(1000, lambda: self._update_time(label))
    
    def update_video_frame(self, frame):
        """
        Update video frame display.
        
        Args:
            frame: OpenCV frame (BGR format)
        """
        if frame is not None:
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Resize to fit display
            height, width = frame_rgb.shape[:2]
            max_width = 600
            max_height = 450
            
            scale = min(max_width/width, max_height/height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            
            frame_resized = cv2.resize(frame_rgb, (new_width, new_height))
            
            # Convert to PhotoImage
            image = Image.fromarray(frame_resized)
            photo = ImageTk.PhotoImage(image=image)
            
            # Update label
            self.video_label.config(image=photo)
            self.video_label.image = photo
    
    def log_message(self, message: str, level: str = "INFO"):
        """
        Add message to log.
        
        Args:
            message: Log message
            level: Log level (INFO, WARNING, ERROR)
        """
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = f"[{timestamp}] [{level}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
        # Color coding
        if level == "ERROR":
            self.log_text.tag_add("error", "end-2l", "end-1l")
            self.log_text.tag_config("error", foreground="#e74c3c")
        elif level == "WARNING":
            self.log_text.tag_add("warning", "end-2l", "end-1l")
            self.log_text.tag_config("warning", foreground="#f39c12")
    
    def update_user(self, username: str):
        """Update authenticated user display."""
        self.authenticated_user.set(username)
        self.log_message(f"User authenticated: {username}", "INFO")
    
    def update_mode(self, mode: str):
        """Update current mode display."""
        self.current_mode.set(mode)
    
    def update_gesture(self, gesture: str):
        """Update gesture status display."""
        self.gesture_status.set(gesture)
    
    def update_voice_status(self, status: str):
        """Update voice status display."""
        self.voice_status.set(status)
    
    def update_status_bar(self, message: str):
        """Update status bar message."""
        self.status_label.config(text=message)
    
    def on_start(self):
        """Handle start button click."""
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.log_message("System started", "INFO")
        
        # Trigger callback if set
        if hasattr(self, 'start_callback'):
            self.start_callback()
    
    def on_stop(self):
        """Handle stop button click."""
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.log_message("System stopped", "INFO")
        
        # Trigger callback if set
        if hasattr(self, 'stop_callback'):
            self.stop_callback()
    
    def on_voice_command(self):
        """Handle voice command button click."""
        self.log_message("Voice command activated", "INFO")
        
        # Trigger callback if set
        if hasattr(self, 'voice_callback'):
            self.voice_callback()
    
    def set_start_callback(self, callback):
        """Set callback for start button."""
        self.start_callback = callback
    
    def set_stop_callback(self, callback):
        """Set callback for stop button."""
        self.stop_callback = callback
    
    def set_voice_callback(self, callback):
        """Set callback for voice command button."""
        self.voice_callback = callback
    
    def run(self):
        """Run the dashboard."""
        self.logger.info("Starting dashboard")
        self.root.mainloop()
    
    def close(self):
        """Close the dashboard."""
        self.logger.info("Closing dashboard")
        self.root.quit()
        self.root.destroy()
