import threading
import time
from typing import Callable, Optional, Dict, List
import keyboard
from utils import print_message

class HotkeyHandler:

    def __init__(self, stop_callback: Callable = None):
        self.stop_callback = stop_callback
        self.hotkey_combination = None
        self.is_monitoring = False
        self.monitor_thread = None
        self._stop_event = threading.Event()
        
        # Hotkey mapping for consistent parsing
        self.key_mapping = {
            'ctrl': 'ctrl',
            'control': 'ctrl',
            'shift': 'shift',
            'alt': 'alt',
            'option': 'alt',  # For Mac compatibility
            'cmd': 'cmd',
            'command': 'cmd',
            'space': 'space',
            'enter': 'enter',
            'return': 'enter',
            'esc': 'esc',
            'escape': 'esc',
            'tab': 'tab',
            'delete': 'delete',
            'del': 'delete',
            'backspace': 'backspace'
        }
    
    def parse_hotkey(self, hotkey_str: str) -> Optional[str]:

        if not hotkey_str:
            return None
        
        try:
            # Split by '+' and normalize each part
            parts = [part.strip().lower() for part in hotkey_str.split('+')]
            normalized_parts = []
            
            for part in parts:
                # Map common variations to standard names
                mapped_key = self.key_mapping.get(part, part)
                normalized_parts.append(mapped_key)
            
            # Validate the combination
            if self._validate_combination(normalized_parts):
                return '+'.join(normalized_parts)
            else:
                return None
                
        except Exception as e:
            print_message(f"Error parsing hotkey '{hotkey_str}': {e}")
            return None
    
    def _validate_combination(self, parts: List[str]) -> bool:

        if len(parts) < 2:
            return False
        
        # Define valid modifiers and keys
        valid_modifiers = ['ctrl', 'shift', 'alt', 'cmd']
        valid_keys = (list('abcdefghijklmnopqrstuvwxyz') + 
                     list('0123456789') +
                     [f'f{i}' for i in range(1, 13)] +
                     ['space', 'enter', 'esc', 'tab', 'delete', 'backspace'])
        
        # Check if at least one modifier is present (except for function keys)
        modifiers = parts[:-1]
        target_key = parts[-1]
        
        # Function keys can work without modifiers in some cases
        if not target_key.startswith('f') and not any(mod in valid_modifiers for mod in modifiers):
            return False
        
        # Validate each modifier
        for modifier in modifiers:
            if modifier not in valid_modifiers:
                return False
        
        # Validate target key
        if target_key not in valid_keys:
            return False
        
        return True
    
    def register_hotkey(self, hotkey_str: str) -> bool:

        try:
            # Parse and validate hotkey
            normalized_hotkey = self.parse_hotkey(hotkey_str)
            if not normalized_hotkey:
                print_message(f"Invalid hotkey format: {hotkey_str}")
                return False
            
            self.hotkey_combination = normalized_hotkey
            print_message(f"Hotkey registered: {self.hotkey_combination}")
            return True
            
        except Exception as e:
            print_message(f"Failed to register hotkey '{hotkey_str}': {e}")
            return False
    
    def start_monitoring(self) -> bool:

        if not self.hotkey_combination:
            print_message("No hotkey registered for monitoring")
            return False
        
        if self.is_monitoring:
            print_message("Hotkey monitoring is already active")
            return True
        
        try:
            self._stop_event.clear()
            self.monitor_thread = threading.Thread(target=self._monitor_hotkey, daemon=True)
            self.monitor_thread.start()
            self.is_monitoring = True
            print_message(f"Started monitoring hotkey: {self.hotkey_combination}")
            return True
            
        except Exception as e:
            print_message(f"Failed to start hotkey monitoring: {e}")
            return False
    
    def stop_monitoring(self):
        if not self.is_monitoring:
            return
        
        try:
            self._stop_event.set()
            self.is_monitoring = False
            
            # Unhook all keyboard hooks
            keyboard.unhook_all()
            
            # Wait for monitor thread to finish
            if self.monitor_thread and self.monitor_thread.is_alive():
                self.monitor_thread.join(timeout=2.0)
            
            print_message("Stopped hotkey monitoring")
            
        except Exception as e:
            print_message(f"Error stopping hotkey monitoring: {e}")
    
    def _monitor_hotkey(self):
        try:
            # Register the hotkey with the keyboard library
            keyboard.add_hotkey(self.hotkey_combination, self._on_hotkey_pressed)
            print_message(f"Hotkey monitoring active: {self.hotkey_combination}")
            
            # Keep monitoring until stop event is set
            while not self._stop_event.is_set():
                time.sleep(0.1)
                
        except Exception as e:
            print_message(f"Error in hotkey monitoring: {e}")
        finally:
            # Clean up keyboard hooks
            try:
                keyboard.unhook_all()
            except:
                pass
    
    def _on_hotkey_pressed(self):
        try:
            print_message(f"Hotkey pressed: {self.hotkey_combination}")
            print_message("Initiating graceful shutdown...")
            
            # Call the stop callback if provided
            if self.stop_callback:
                self.stop_callback()
            
        except Exception as e:
            print_message(f"Error handling hotkey press: {e}")
    
    def set_stop_callback(self, callback: Callable):

        self.stop_callback = callback
    
    def get_registered_hotkey(self) -> Optional[str]:

        return self.hotkey_combination
    
    def is_hotkey_available(self, hotkey_str: str) -> bool:

        try:
            normalized_hotkey = self.parse_hotkey(hotkey_str)
            if not normalized_hotkey:
                return False
            
            # Try to temporarily register the hotkey
            test_registered = False
            try:
                keyboard.add_hotkey(normalized_hotkey, lambda: None)
                test_registered = True
                keyboard.remove_hotkey(normalized_hotkey)
                return True
            except:
                return False
                
        except Exception:
            return False
    
    def __del__(self):
        try:
            self.stop_monitoring()
        except:
            pass
