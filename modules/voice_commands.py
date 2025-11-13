"""
Voice Commands Module
Handles speech recognition and natural language command processing.
"""

import speech_recognition as sr
import pyttsx3
from typing import Optional, Tuple
import re

from .utils import Logger


class VoiceCommandProcessor:
    """Handles voice command recognition and processing."""
    
    def __init__(self, language: str = "en-US", timeout: int = 5):
        """
        Initialize voice command processor.
        
        Args:
            language: Recognition language
            timeout: Listening timeout in seconds
        """
        self.logger = Logger("voice_commands")
        
        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Initialize text-to-speech
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)
        self.tts_engine.setProperty('volume', 0.9)
        
        self.language = language
        self.timeout = timeout
        
        # Command patterns
        self.command_patterns = {
            'open': r'open\s+(\w+)',
            'close': r'close\s+(\w+)',
            'search': r'search\s+(.+)',
            'volume_up': r'(volume\s+up|increase\s+volume)',
            'volume_down': r'(volume\s+down|decrease\s+volume)',
            'mute': r'mute',
            'unmute': r'unmute',
            'screenshot': r'(take\s+screenshot|screenshot)',
            'minimize': r'minimize',
            'maximize': r'maximize',
            'shutdown': r'(shutdown|shut\s+down)',
            'restart': r'restart',
            'sleep': r'sleep',
            'lock': r'lock',
            'help': r'help',
            'stop': r'(stop|exit|quit)'
        }
        
        # Adjust for ambient noise
        with self.microphone as source:
            self.logger.info("Calibrating for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        
        self.logger.info("Voice Command Processor initialized")
    
    def speak(self, text: str):
        """
        Convert text to speech.
        
        Args:
            text: Text to speak
        """
        try:
            self.logger.info(f"Speaking: {text}")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.logger.error(f"TTS error: {str(e)}")
    
    def listen(self, prompt: str = None) -> Optional[str]:
        """
        Listen for voice input.
        
        Args:
            prompt: Optional prompt to speak before listening
            
        Returns:
            Recognized text or None
        """
        if prompt:
            self.speak(prompt)
        
        try:
            with self.microphone as source:
                self.logger.info("Listening...")
                print("🎤 Listening... (speak now)")
                
                audio = self.recognizer.listen(
                    source,
                    timeout=self.timeout,
                    phrase_time_limit=5
                )
                
                self.logger.info("Processing speech...")
                print("⏳ Processing...")
                
                # Recognize speech using Google Speech Recognition
                text = self.recognizer.recognize_google(audio, language=self.language)
                
                self.logger.info(f"Recognized: {text}")
                print(f"✓ You said: {text}")
                
                return text.lower()
        
        except sr.WaitTimeoutError:
            self.logger.warning("Listening timeout")
            print("⚠ No speech detected")
            return None
        
        except sr.UnknownValueError:
            self.logger.warning("Could not understand audio")
            print("⚠ Could not understand audio")
            return None
        
        except sr.RequestError as e:
            self.logger.error(f"Recognition service error: {str(e)}")
            print(f"❌ Recognition service error: {str(e)}")
            return None
        
        except Exception as e:
            self.logger.error(f"Listening error: {str(e)}")
            return None
    
    def parse_command(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Parse command from text.
        
        Args:
            text: Input text
            
        Returns:
            Tuple of (command_type, argument)
        """
        if not text:
            return None, None
        
        text = text.lower().strip()
        
        # Check each command pattern
        for command_type, pattern in self.command_patterns.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                # Extract argument if present
                if match.groups():
                    argument = match.group(1).strip()
                    self.logger.info(f"Command: {command_type}, Argument: {argument}")
                    return command_type, argument
                else:
                    self.logger.info(f"Command: {command_type}")
                    return command_type, None
        
        # No pattern matched
        self.logger.warning(f"Unknown command: {text}")
        return 'unknown', text
    
    def get_command(self, prompt: str = None) -> Tuple[Optional[str], Optional[str]]:
        """
        Listen and parse voice command.
        
        Args:
            prompt: Optional prompt before listening
            
        Returns:
            Tuple of (command_type, argument)
        """
        text = self.listen(prompt)
        if text:
            return self.parse_command(text)
        return None, None
    
    def confirm_action(self, action: str) -> bool:
        """
        Ask for voice confirmation.
        
        Args:
            action: Action to confirm
            
        Returns:
            True if confirmed, False otherwise
        """
        self.speak(f"Are you sure you want to {action}? Say yes or no.")
        
        response = self.listen()
        
        if response and ('yes' in response or 'confirm' in response or 'sure' in response):
            self.logger.info(f"Action confirmed: {action}")
            return True
        else:
            self.logger.info(f"Action cancelled: {action}")
            return False
    
    def provide_help(self):
        """Provide voice command help."""
        help_text = """
        Available voice commands:
        Open application - say 'open' followed by application name
        Close application - say 'close' followed by application name
        Search - say 'search' followed by your query
        Volume up or down - say 'volume up' or 'volume down'
        Mute or unmute - say 'mute' or 'unmute'
        Take screenshot - say 'take screenshot'
        Minimize or maximize - say 'minimize' or 'maximize'
        System commands - say 'shutdown', 'restart', 'sleep', or 'lock'
        Stop - say 'stop', 'exit', or 'quit' to end voice control
        """
        
        print(help_text)
        self.speak("I can help you with various commands. Check the console for a full list.")
    
    def cleanup(self):
        """Release resources."""
        try:
            self.tts_engine.stop()
        except:
            pass
        self.logger.info("Voice Command Processor cleaned up")
