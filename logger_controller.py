import threading
import time
import signal
import sys
import os
import glob
from typing import List, Optional, Dict, Any

from mouse_logger import MouseLogger
from keyboard_logger import KeyboardLogger
from screenshot_logger import ScreenshotLogger
from audio_logger import AudioLogger
from utils import print_message
from constants import (
    ENABLE_KEYBOARD, ENABLE_MOUSE, ENABLE_SCREENSHOT, ENABLE_AUDIO,
    LOG_DIR, IMAGE_DIR, AUDIO_DIR
)

class LoggerController:
    
    def __init__(self):
        self.loggers: Dict[str, Any] = {}
        self.is_running = False
        self.stop_event = threading.Event()
        self.shutdown_callback = None
        
        # Signal handlers for graceful shutdown
        self._setup_signal_handlers()
        
        # Ensure required directories exist
        self._create_directories()
    
    def _setup_signal_handlers(self):
        try:
            # Store original signal handlers
            self.original_sigint_handler = signal.signal(signal.SIGINT, signal.SIG_DFL)
            
            # Handle termination signal (SIGTERM) on Unix systems
            if hasattr(signal, 'SIGTERM'):
                signal.signal(signal.SIGTERM, self._signal_handler)
                
        except Exception as e:
            print_message(f"Warning: Could not setup signal handlers: {e}")
    
    def enable_signal_handlers(self):
        try:
            signal.signal(signal.SIGINT, self._signal_handler)
        except Exception as e:
            print_message(f"Warning: Could not enable signal handlers: {e}")
    
    def disable_signal_handlers(self):
        try:
            signal.signal(signal.SIGINT, signal.SIG_DFL)
        except Exception as e:
            print_message(f"Warning: Could not disable signal handlers: {e}")
    
    def _signal_handler(self, signum, frame):
        print_message(f"\\nReceived signal {signum}. Initiating graceful shutdown...")
        self.stop_all_loggers()
    
    def _create_directories(self):
        directories = [LOG_DIR, IMAGE_DIR, AUDIO_DIR]
        
        for directory in directories:
            try:
                os.makedirs(directory, exist_ok=True)
            except Exception as e:
                print_message(f"Warning: Could not create directory {directory}: {e}")
    
    def start_loggers(self, log_format='json') -> bool:

        if self.is_running:
            print_message("Loggers are already running")
            return False
        try:
            self.stop_event.clear()
            started_loggers = []
            # Start mouse logger
            if ENABLE_MOUSE:
                try:
                    mouse_logger = MouseLogger(log_format=log_format)
                    mouse_logger.daemon = True
                    mouse_logger.start()
                    self.loggers['mouse'] = mouse_logger
                    started_loggers.append('Mouse')
                    print_message("Mouse logger started")
                except Exception as e:
                    print_message(f"Failed to start mouse logger: {e}")
            # Start keyboard logger
            if ENABLE_KEYBOARD:
                try:
                    keyboard_logger = KeyboardLogger(log_format=log_format)
                    keyboard_logger.daemon = True
                    keyboard_logger.start()
                    self.loggers['keyboard'] = keyboard_logger
                    started_loggers.append('Keyboard')
                    print_message("Keyboard logger started")
                except Exception as e:
                    print_message(f"Failed to start keyboard logger: {e}")
            # Start screenshot logger
            if ENABLE_SCREENSHOT:
                try:
                    screenshot_logger = ScreenshotLogger(log_format=log_format)
                    screenshot_logger.daemon = True
                    screenshot_logger.start()
                    self.loggers['screenshot'] = screenshot_logger
                    started_loggers.append('Screenshot')
                    print_message("Screenshot logger started")
                except Exception as e:
                    print_message(f"Failed to start screenshot logger: {e}")
            # Start audio logger
            if ENABLE_AUDIO:
                try:
                    audio_logger = AudioLogger(log_format=log_format)
                    audio_logger.daemon = True
                    audio_logger.start()
                    self.loggers['audio'] = audio_logger
                    started_loggers.append('Audio')
                    print_message("Audio logger started")
                except Exception as e:
                    print_message(f"Failed to start audio logger: {e}")
            if started_loggers:
                self.is_running = True
                print_message(f"Started loggers: {', '.join(started_loggers)}")
                return True
            else:
                print_message("No loggers were started. Check your configuration.")
                return False
        except Exception as e:
            print_message(f"Error starting loggers: {e}")
            self.stop_all_loggers()
            return False
    
    def stop_all_loggers(self):
        if not self.is_running:
            return
        
        print_message("Stopping all loggers...")
        self.stop_event.set()
        
        # Stop each logger
        stopped_loggers = []
        for logger_name, logger in self.loggers.items():
            try:
                if hasattr(logger, '_stop_event'):
                    logger._stop_event.set()
                
                # Wait for logger to stop (with timeout)
                if logger.is_alive():
                    logger.join(timeout=3.0)
                    
                if not logger.is_alive():
                    stopped_loggers.append(logger_name.capitalize())
                else:
                    print_message(f"Warning: {logger_name} logger did not stop gracefully")
                    
            except Exception as e:
                print_message(f"Error stopping {logger_name} logger: {e}")
        
        # Clear the loggers dictionary
        self.loggers.clear()
        self.is_running = False
        
        if stopped_loggers:
            print_message(f"Stopped loggers: {', '.join(stopped_loggers)}")
        
        # Call shutdown callback if set
        if self.shutdown_callback:
            try:
                self.shutdown_callback()
            except Exception as e:
                print_message(f"Error in shutdown callback: {e}")
        
        print_message("All loggers stopped successfully")
    
    def get_logger_status(self) -> Dict[str, bool]:

        status = {}
        for logger_name, logger in self.loggers.items():
            try:
                status[logger_name] = logger.is_alive() if logger else False
            except:
                status[logger_name] = False
        return status
    
    def is_any_logger_running(self) -> bool:

        return self.is_running and any(
            logger.is_alive() for logger in self.loggers.values() if logger
        )
    
    def wait_for_stop(self, timeout: Optional[float] = None):

        if not self.is_running:
            return
        
        try:
            # Wait for stop event or timeout
            self.stop_event.wait(timeout)
            
            # Wait for all logger threads to finish
            for logger in self.loggers.values():
                if logger and logger.is_alive():
                    logger.join(timeout=1.0)
                    
        except KeyboardInterrupt:
            print_message("\\nForced shutdown requested")
            self.stop_all_loggers()
    
    def force_stop_all(self):
        print_message("Force stopping all loggers...")
        
        for logger_name, logger in self.loggers.items():
            try:
                if logger and logger.is_alive():
                    # Force terminate the thread (not recommended but necessary for force stop)
                    print_message(f"Force stopping {logger_name} logger")
                    
            except Exception as e:
                print_message(f"Error force stopping {logger_name}: {e}")
        
        self.loggers.clear()
        self.is_running = False
        self.stop_event.set()
    
    def clean_log_files(self) -> bool:

        try:
            # Get all files to delete
            file_patterns = [
                f"{LOG_DIR}*",
                f"{IMAGE_DIR}*",
                f"{AUDIO_DIR}*"
            ]
            
            deleted_files = []
            errors = []
            
            for pattern in file_patterns:
                file_list = glob.glob(pattern)
                for file_path in file_list:
                    try:
                        if os.path.isfile(file_path):
                            os.remove(file_path)
                            deleted_files.append(file_path)
                    except Exception as e:
                        errors.append(f"{file_path}: {e}")
            
            if deleted_files:
                print_message(f"Deleted {len(deleted_files)} files")
            else:
                print_message("No files to delete")
            
            if errors:
                print_message(f"Errors deleting {len(errors)} files:")
                for error in errors[:5]:  # Show first 5 errors
                    print_message(f"  {error}")
                if len(errors) > 5:
                    print_message(f"  ... and {len(errors) - 5} more errors")
                return len(deleted_files) > 0
            
            return True
            
        except Exception as e:
            print_message(f"Error cleaning log files: {e}")
            return False
    
    def view_log_files(self) -> Dict[str, List[str]]:

        try:
            log_files = {
                'log': [],
                'images': [],
                'audio': []
            }
            
            # Get log files
            log_files['log'] = glob.glob(f"{LOG_DIR}*.json") + glob.glob(f"{LOG_DIR}*.txt")
            log_files['images'] = glob.glob(f"{IMAGE_DIR}*.png") + glob.glob(f"{IMAGE_DIR}*.jpg")
            log_files['audio'] = glob.glob(f"{AUDIO_DIR}*.wav") + glob.glob(f"{AUDIO_DIR}*.mp3")
            
            # Sort files by modification time (newest first)
            for file_type in log_files:
                log_files[file_type].sort(key=lambda x: os.path.getmtime(x), reverse=True)
            
            return log_files
            
        except Exception as e:
            print_message(f"Error viewing log files: {e}")
            return {'log': [], 'images': [], 'audio': []}
    
    def set_shutdown_callback(self, callback):

        self.shutdown_callback = callback
    
    def __del__(self):
        try:
            if self.is_running:
                self.stop_all_loggers()
        except:
            pass
