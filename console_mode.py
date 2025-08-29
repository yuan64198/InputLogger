import os
import sys
import ctypes
import threading
import time
from typing import Optional
from utils import print_message

class ConsoleDisplayMode:
    
    def __init__(self):
        self.is_hidden = False
        self.original_console_state = None
        self.console_handle = None
        
        # Windows API constants
        self.SW_HIDE = 0
        self.SW_SHOW = 1
        self.SW_MINIMIZE = 6
        self.SW_RESTORE = 9
        
        # Get console window handle if on Windows
        if os.name == 'nt':
            try:
                self.console_handle = ctypes.windll.kernel32.GetConsoleWindow()
            except Exception as e:
                print_message(f"Warning: Could not get console handle: {e}")
    
    def hide_console(self) -> bool:

        if os.name != 'nt':
            print_message("Console hiding is only supported on Windows")
            return False
        
        if self.is_hidden:
            print_message("Console is already hidden")
            return True
        
        try:
            if self.console_handle:
                # Hide the console window
                ctypes.windll.user32.ShowWindow(self.console_handle, self.SW_HIDE)
                self.is_hidden = True
                print_message("Console window hidden")
                return True
            else:
                print_message("Could not hide console: No console handle available")
                return False
                
        except Exception as e:
            print_message(f"Failed to hide console: {e}")
            return False
    
    def show_console(self) -> bool:

        if os.name != 'nt':
            return True  # On non-Windows, console is always "shown"
        
        if not self.is_hidden:
            return True  # Already shown
        
        try:
            if self.console_handle:
                # Show and restore the console window
                ctypes.windll.user32.ShowWindow(self.console_handle, self.SW_RESTORE)
                self.is_hidden = False
                print_message("Console window restored")
                return True
            else:
                print_message("Could not show console: No console handle available")
                return False
                
        except Exception as e:
            print_message(f"Failed to show console: {e}")
            return False
    
    def minimize_console(self) -> bool:

        if os.name != 'nt':
            return False
        
        try:
            if self.console_handle:
                ctypes.windll.user32.ShowWindow(self.console_handle, self.SW_MINIMIZE)
                print_message("Console window minimized")
                return True
            else:
                return False
                
        except Exception as e:
            print_message(f"Failed to minimize console: {e}")
            return False
    
    def is_console_visible(self) -> bool:

        if os.name != 'nt':
            return True  # Assume visible on non-Windows
        
        try:
            if self.console_handle:
                # Check if window is visible
                return ctypes.windll.user32.IsWindowVisible(self.console_handle) != 0
            else:
                return True  # Assume visible if we can't check
                
        except Exception:
            return True  # Assume visible on error
    
    def set_console_title(self, title: str):

        try:
            if os.name == 'nt':
                ctypes.windll.kernel32.SetConsoleTitleW(title)
            else:
                # For Unix-like systems
                sys.stdout.write(f"\x1b]2;{title}\x07")
                sys.stdout.flush()
        except Exception as e:
            print_message(f"Could not set console title: {e}")
    
    def disable_close_button(self) -> bool:

        if os.name != 'nt':
            return False
        
        try:
            if self.console_handle:
                # Get system menu handle
                hmenu = ctypes.windll.user32.GetSystemMenu(self.console_handle, False)
                if hmenu:
                    # Disable the close menu item
                    ctypes.windll.user32.EnableMenuItem(hmenu, 0xF060, 0x00000001)
                    return True
            return False
            
        except Exception as e:
            print_message(f"Could not disable close button: {e}")
            return False
    
    def enable_close_button(self) -> bool:

        if os.name != 'nt':
            return False
        
        try:
            if self.console_handle:
                # Get system menu handle
                hmenu = ctypes.windll.user32.GetSystemMenu(self.console_handle, False)
                if hmenu:
                    # Enable the close menu item
                    ctypes.windll.user32.EnableMenuItem(hmenu, 0xF060, 0x00000000)
                    return True
            return False
            
        except Exception as e:
            print_message(f"Could not enable close button: {e}")
            return False
    
    def get_console_position(self) -> Optional[tuple]:

        if os.name != 'nt':
            return None
        
        try:
            if self.console_handle:
                rect = ctypes.wintypes.RECT()
                if ctypes.windll.user32.GetWindowRect(self.console_handle, ctypes.byref(rect)):
                    return (rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top)
            return None
            
        except Exception:
            return None
    
    def set_console_position(self, x: int, y: int, width: int = None, height: int = None) -> bool:

        if os.name != 'nt':
            return False
        
        try:
            if self.console_handle:
                # Get current size if width/height not provided
                if width is None or height is None:
                    current_pos = self.get_console_position()
                    if current_pos:
                        if width is None:
                            width = current_pos[2]
                        if height is None:
                            height = current_pos[3]
                    else:
                        width = width or 800
                        height = height or 600
                
                # Set window position and size
                success = ctypes.windll.user32.SetWindowPos(
                    self.console_handle, 0, x, y, width, height, 0x0040
                )
                return success != 0
            return False
            
        except Exception as e:
            print_message(f"Could not set console position: {e}")
            return False
    
    def flash_console(self, times: int = 3):

        if os.name != 'nt' or not self.console_handle:
            return
        
        def flash_worker():
            try:
                for _ in range(times):
                    ctypes.windll.user32.FlashWindow(self.console_handle, True)
                    time.sleep(0.5)
            except Exception:
                pass
        
        # Run flashing in a separate thread to not block
        flash_thread = threading.Thread(target=flash_worker, daemon=True)
        flash_thread.start()
    
    def bring_to_front(self) -> bool:

        if os.name != 'nt':
            return False
        
        try:
            if self.console_handle:
                # Bring window to foreground
                ctypes.windll.user32.SetForegroundWindow(self.console_handle)
                ctypes.windll.user32.BringWindowToTop(self.console_handle)
                return True
            return False
            
        except Exception as e:
            print_message(f"Could not bring console to front: {e}")
            return False
    
    def __del__(self):
        try:
            # Ensure console is shown when object is destroyed
            if self.is_hidden:
                self.show_console()
        except:
            pass
