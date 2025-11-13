"""
System Control Module
Handles system operations like opening apps, screenshots, volume control, etc.
"""

import os
import subprocess
import platform
import pyautogui
from datetime import datetime
from pathlib import Path
from typing import Optional

from .utils import Logger, ensure_directory


class SystemController:
    """Handles system-level operations and controls."""
    
    def __init__(self, screenshot_dir: str = "screenshots"):
        """
        Initialize system controller.
        
        Args:
            screenshot_dir: Directory to save screenshots
        """
        self.logger = Logger("system_control")
        self.screenshot_dir = ensure_directory(screenshot_dir)
        self.os_type = platform.system()
        
        # Application mappings for different OS
        self.app_mappings = {
            'Windows': {
                'notepad': 'notepad.exe',
                'calculator': 'calc.exe',
                'paint': 'mspaint.exe',
                'chrome': 'chrome.exe',
                'firefox': 'firefox.exe',
                'edge': 'msedge.exe',
                'explorer': 'explorer.exe',
                'cmd': 'cmd.exe',
                'powershell': 'powershell.exe',
                'word': 'winword.exe',
                'excel': 'excel.exe',
                'outlook': 'outlook.exe'
            },
            'Linux': {
                'terminal': 'gnome-terminal',
                'firefox': 'firefox',
                'chrome': 'google-chrome',
                'calculator': 'gnome-calculator',
                'files': 'nautilus',
                'gedit': 'gedit'
            },
            'Darwin': {  # macOS
                'safari': 'Safari',
                'chrome': 'Google Chrome',
                'firefox': 'Firefox',
                'terminal': 'Terminal',
                'calculator': 'Calculator',
                'finder': 'Finder'
            }
        }
        
        self.logger.info(f"System Controller initialized for {self.os_type}")
    
    def open_application(self, app_name: str) -> bool:
        """
        Open an application.
        
        Args:
            app_name: Application name
            
        Returns:
            True if successful, False otherwise
        """
        try:
            app_name = app_name.lower().strip()
            self.logger.info(f"Opening application: {app_name}")
            
            # Get application command
            app_command = self.app_mappings.get(self.os_type, {}).get(app_name)
            
            if not app_command:
                # Try to open directly
                app_command = app_name
            
            if self.os_type == 'Windows':
                subprocess.Popen(app_command, shell=True)
            elif self.os_type == 'Darwin':  # macOS
                subprocess.Popen(['open', '-a', app_command])
            else:  # Linux
                subprocess.Popen([app_command])
            
            self.logger.info(f"Application opened: {app_name}")
            return True
        
        except Exception as e:
            self.logger.error(f"Failed to open application {app_name}: {str(e)}")
            return False
    
    def close_application(self, app_name: str) -> bool:
        """
        Close an application.
        
        Args:
            app_name: Application name
            
        Returns:
            True if successful, False otherwise
        """
        try:
            app_name = app_name.lower().strip()
            self.logger.info(f"Closing application: {app_name}")
            
            if self.os_type == 'Windows':
                subprocess.run(['taskkill', '/F', '/IM', f'{app_name}.exe'], 
                             capture_output=True)
            elif self.os_type == 'Darwin':  # macOS
                subprocess.run(['killall', app_name])
            else:  # Linux
                subprocess.run(['pkill', '-f', app_name])
            
            self.logger.info(f"Application closed: {app_name}")
            return True
        
        except Exception as e:
            self.logger.error(f"Failed to close application {app_name}: {str(e)}")
            return False
    
    def take_screenshot(self, filename: str = None) -> Optional[str]:
        """
        Take a screenshot.
        
        Args:
            filename: Optional filename (auto-generated if None)
            
        Returns:
            Path to screenshot file or None
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"screenshot_{timestamp}.png"
            
            filepath = self.screenshot_dir / filename
            
            screenshot = pyautogui.screenshot()
            screenshot.save(str(filepath))
            
            self.logger.info(f"Screenshot saved: {filepath}")
            return str(filepath)
        
        except Exception as e:
            self.logger.error(f"Screenshot error: {str(e)}")
            return None
    
    def set_volume(self, level: int) -> bool:
        """
        Set system volume.
        
        Args:
            level: Volume level (0-100)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            level = max(0, min(100, level))  # Clamp to 0-100
            
            if self.os_type == 'Windows':
                # Use nircmd or pycaw for Windows
                try:
                    from ctypes import cast, POINTER
                    from comtypes import CLSCTX_ALL
                    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                    
                    devices = AudioUtilities.GetSpeakers()
                    interface = devices.Activate(
                        IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                    volume = cast(interface, POINTER(IAudioEndpointVolume))
                    
                    # Set volume (0.0 to 1.0)
                    volume.SetMasterVolumeLevelScalar(level / 100.0, None)
                    
                    self.logger.info(f"Volume set to {level}%")
                    return True
                except ImportError:
                    self.logger.warning("pycaw not installed, using alternative method")
                    # Fallback: use nircmd if available
                    subprocess.run(['nircmd', 'setsysvolume', str(int(level * 655.35))])
                    return True
            
            elif self.os_type == 'Darwin':  # macOS
                subprocess.run(['osascript', '-e', 
                              f'set volume output volume {level}'])
                self.logger.info(f"Volume set to {level}%")
                return True
            
            else:  # Linux
                subprocess.run(['amixer', 'set', 'Master', f'{level}%'])
                self.logger.info(f"Volume set to {level}%")
                return True
        
        except Exception as e:
            self.logger.error(f"Volume control error: {str(e)}")
            return False
    
    def volume_up(self, step: int = 10) -> bool:
        """Increase volume."""
        # This is a simplified version - actual implementation would get current volume
        self.logger.info(f"Increasing volume by {step}%")
        
        try:
            if self.os_type == 'Windows':
                for _ in range(step // 2):
                    pyautogui.press('volumeup')
            elif self.os_type == 'Darwin':
                subprocess.run(['osascript', '-e', 
                              'set volume output volume (output volume of (get volume settings) + 10)'])
            else:
                subprocess.run(['amixer', 'set', 'Master', f'{step}%+'])
            
            return True
        except Exception as e:
            self.logger.error(f"Volume up error: {str(e)}")
            return False
    
    def volume_down(self, step: int = 10) -> bool:
        """Decrease volume."""
        self.logger.info(f"Decreasing volume by {step}%")
        
        try:
            if self.os_type == 'Windows':
                for _ in range(step // 2):
                    pyautogui.press('volumedown')
            elif self.os_type == 'Darwin':
                subprocess.run(['osascript', '-e', 
                              'set volume output volume (output volume of (get volume settings) - 10)'])
            else:
                subprocess.run(['amixer', 'set', 'Master', f'{step}%-'])
            
            return True
        except Exception as e:
            self.logger.error(f"Volume down error: {str(e)}")
            return False
    
    def mute(self) -> bool:
        """Mute system audio."""
        try:
            self.logger.info("Muting audio")
            
            if self.os_type == 'Windows':
                pyautogui.press('volumemute')
            elif self.os_type == 'Darwin':
                subprocess.run(['osascript', '-e', 'set volume with output muted'])
            else:
                subprocess.run(['amixer', 'set', 'Master', 'mute'])
            
            return True
        except Exception as e:
            self.logger.error(f"Mute error: {str(e)}")
            return False
    
    def unmute(self) -> bool:
        """Unmute system audio."""
        try:
            self.logger.info("Unmuting audio")
            
            if self.os_type == 'Windows':
                pyautogui.press('volumemute')
            elif self.os_type == 'Darwin':
                subprocess.run(['osascript', '-e', 'set volume without output muted'])
            else:
                subprocess.run(['amixer', 'set', 'Master', 'unmute'])
            
            return True
        except Exception as e:
            self.logger.error(f"Unmute error: {str(e)}")
            return False
    
    def minimize_window(self) -> bool:
        """Minimize active window."""
        try:
            if self.os_type == 'Windows':
                pyautogui.hotkey('win', 'down')
            elif self.os_type == 'Darwin':
                pyautogui.hotkey('command', 'm')
            else:
                pyautogui.hotkey('super', 'h')
            
            self.logger.info("Window minimized")
            return True
        except Exception as e:
            self.logger.error(f"Minimize error: {str(e)}")
            return False
    
    def maximize_window(self) -> bool:
        """Maximize active window."""
        try:
            if self.os_type == 'Windows':
                pyautogui.hotkey('win', 'up')
            elif self.os_type == 'Darwin':
                # macOS doesn't have a direct maximize hotkey
                pass
            else:
                pyautogui.hotkey('super', 'up')
            
            self.logger.info("Window maximized")
            return True
        except Exception as e:
            self.logger.error(f"Maximize error: {str(e)}")
            return False
    
    def search_web(self, query: str) -> bool:
        """
        Search the web.
        
        Args:
            query: Search query
            
        Returns:
            True if successful, False otherwise
        """
        try:
            import webbrowser
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            
            self.logger.info(f"Web search: {query}")
            return True
        except Exception as e:
            self.logger.error(f"Web search error: {str(e)}")
            return False
    
    def shutdown(self) -> bool:
        """Shutdown system."""
        try:
            self.logger.critical("System shutdown initiated")
            
            if self.os_type == 'Windows':
                subprocess.run(['shutdown', '/s', '/t', '5'])
            elif self.os_type == 'Darwin':
                subprocess.run(['sudo', 'shutdown', '-h', 'now'])
            else:
                subprocess.run(['shutdown', '-h', 'now'])
            
            return True
        except Exception as e:
            self.logger.error(f"Shutdown error: {str(e)}")
            return False
    
    def restart(self) -> bool:
        """Restart system."""
        try:
            self.logger.critical("System restart initiated")
            
            if self.os_type == 'Windows':
                subprocess.run(['shutdown', '/r', '/t', '5'])
            elif self.os_type == 'Darwin':
                subprocess.run(['sudo', 'shutdown', '-r', 'now'])
            else:
                subprocess.run(['shutdown', '-r', 'now'])
            
            return True
        except Exception as e:
            self.logger.error(f"Restart error: {str(e)}")
            return False
    
    def sleep(self) -> bool:
        """Put system to sleep."""
        try:
            self.logger.info("System sleep initiated")
            
            if self.os_type == 'Windows':
                subprocess.run(['rundll32.exe', 'powrprof.dll,SetSuspendState', '0,1,0'])
            elif self.os_type == 'Darwin':
                subprocess.run(['pmset', 'sleepnow'])
            else:
                subprocess.run(['systemctl', 'suspend'])
            
            return True
        except Exception as e:
            self.logger.error(f"Sleep error: {str(e)}")
            return False
    
    def lock_system(self) -> bool:
        """Lock system."""
        try:
            self.logger.info("System lock initiated")
            
            if self.os_type == 'Windows':
                subprocess.run(['rundll32.exe', 'user32.dll,LockWorkStation'])
            elif self.os_type == 'Darwin':
                subprocess.run(['/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession', '-suspend'])
            else:
                subprocess.run(['gnome-screensaver-command', '-l'])
            
            return True
        except Exception as e:
            self.logger.error(f"Lock error: {str(e)}")
            return False
