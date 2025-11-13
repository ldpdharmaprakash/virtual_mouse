"""
Utility Functions Module
Provides helper functions for logging, file operations, and common utilities.
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path


class Logger:
    """Custom logger for the AI Virtual Mouse project."""
    
    def __init__(self, name: str, log_dir: str = "logs"):
        """Initialize logger with specified name and directory."""
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        log_file = self.log_dir / f"{name}_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def debug(self, message: str):
        """Log debug message."""
        self.logger.debug(message)
    
    def info(self, message: str):
        """Log info message."""
        self.logger.info(message)
    
    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message."""
        self.logger.error(message)
    
    def critical(self, message: str):
        """Log critical message."""
        self.logger.critical(message)


class ConfigManager:
    """Manages configuration settings for the application."""
    
    def __init__(self, config_path: str = "config/settings.json"):
        """Initialize configuration manager."""
        self.config_path = Path(config_path)
        self.config = self.load_config()
    
    def load_config(self) -> dict:
        """Load configuration from JSON file."""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        else:
            return self.create_default_config()
    
    def create_default_config(self) -> dict:
        """Create default configuration."""
        default_config = {
            "face_auth": {
                "model": "Facenet",
                "detector_backend": "opencv",
                "threshold": 0.6,
                "enforce_detection": True
            },
            "voice_auth": {
                "sample_rate": 16000,
                "threshold": 0.7,
                "min_duration": 2
            },
            "gesture_control": {
                "min_detection_confidence": 0.7,
                "min_tracking_confidence": 0.5,
                "smoothing_factor": 0.5
            },
            "voice_commands": {
                "language": "en-US",
                "timeout": 5,
                "phrase_time_limit": 5
            },
            "system": {
                "screenshot_dir": "screenshots",
                "data_dir": "data",
                "log_level": "INFO"
            }
        }
        
        self.config_path.parent.mkdir(exist_ok=True)
        self.save_config(default_config)
        return default_config
    
    def save_config(self, config: dict = None):
        """Save configuration to file."""
        if config is None:
            config = self.config
        
        self.config_path.parent.mkdir(exist_ok=True)
        with open(self.config_path, 'w') as f:
            json.dump(config, f, indent=4)
    
    def get(self, key: str, default=None):
        """Get configuration value by key (supports dot notation)."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value):
        """Set configuration value by key (supports dot notation)."""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        self.save_config()


def ensure_directory(path: str) -> Path:
    """Ensure directory exists, create if it doesn't."""
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def get_timestamp() -> str:
    """Get current timestamp as formatted string."""
    return datetime.now().strftime('%Y%m%d_%H%M%S')


def save_json(data: dict, filepath: str):
    """Save dictionary to JSON file."""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)


def load_json(filepath: str) -> dict:
    """Load dictionary from JSON file."""
    with open(filepath, 'r') as f:
        return json.load(f)
