import os
import sys
from typing import Optional, Tuple

class MenuSystem:
    
    def __init__(self):
        self.title = "Input Logger Application"
        self.version = "v2.0"
    
    def clear_screen(self):
        """Clear the console screen"""
        try:
            os.system('cls' if os.name == 'nt' else 'clear')
        except:
            pass  # If clearing fails, continue anyway
    
    def print_header(self, title: str = None):
        if title is None:
            title = self.title
        
        print("=" * 50)
        print(f"{'=' * 10} {title} {'=' * 10}")
        print("=" * 50)
        print()
    
    def print_separator(self):
        """Print a separator line"""
        print("-" * 50)
    
    def show_main_menu(self) -> int:

        while True:
            self.clear_screen()
            self.print_header()
            
            print("1. Start Logging")
            print("2. Clean Log Files")
            print("3. View Log Files")
            print("4. Exit")
            print()
            self.print_separator()
            
            try:
                choice = input("Enter your choice (1-4): ").strip()
                
                if choice in ['1', '2', '3', '4']:
                    return int(choice)
                else:
                    self.show_error("Invalid choice. Please select 1, 2, 3, or 4.")
                    self.wait_for_enter()
            except KeyboardInterrupt:
                print("\n\nExiting application...")
                return 4
            except Exception as e:
                self.show_error(f"An error occurred: {e}")
                self.wait_for_enter()
    
    def show_mode_menu(self) -> int:

        while True:
            self.clear_screen()
            self.print_header("Application Mode")
            
            print("1. Normal mode (visible console, use Ctrl+C to stop)")
            print("2. Hidden mode (runs in background, use custom hotkey to stop)")
            print()
            self.print_separator()
            
            try:
                choice = input("Enter your choice (1-2): ").strip()
                
                if choice in ['1', '2']:
                    return int(choice)
                else:
                    self.show_error("Invalid choice. Please select 1 or 2.")
                    self.wait_for_enter()
            except KeyboardInterrupt:
                print("\n\nReturning to main menu...")
                return 0  # Return to main menu
            except Exception as e:
                self.show_error(f"An error occurred: {e}")
                self.wait_for_enter()
    
    def show_hotkey_setup(self) -> Optional[str]:

        self.clear_screen()
        self.print_header("Hidden Mode Hotkey Setup")
        
        print("The application will run hidden. You need to set a hotkey combination to stop it.")
        print()
        print("Examples: ctrl+shift+e, ctrl+alt+q, alt+f4, ctrl+shift+f1")
        print("Alternative formats: ^E (Ctrl+E), ^shift+e, ctrl-alt-q")
        print("Supported keys: ctrl, shift, alt, a-z, f1-f12, esc, space, enter")
        print()
        print("Type your hotkey combination and press ENTER to confirm.")
        print("You can keep typing new combinations to change it.")
        print("Press ENTER alone to confirm the current hotkey.")
        print("Press Ctrl+C to cancel and return to main menu.")
        print()
        self.print_separator()
        
        pending_hotkey = "(none)"
        
        while True:
            try:
                print(f"Current pending hotkey: {pending_hotkey}")
                print()
                
                user_input = input("Hotkey: ").strip().lower()
                
                if user_input == "":
                    if pending_hotkey != "(none)":
                        self.show_success(f"Hotkey '{pending_hotkey}' confirmed!")
                        self.wait_for_enter()
                        return pending_hotkey
                    else:
                        self.show_error("No hotkey set. Please enter a hotkey combination.")
                        continue
                
                # Normalize and validate hotkey format
                normalized_hotkey = self.normalize_hotkey_input(user_input)
                if normalized_hotkey and self.validate_hotkey(normalized_hotkey):
                    pending_hotkey = normalized_hotkey
                    # Show success message for the normalized hotkey
                    if normalized_hotkey != user_input.strip().lower():
                        print(f"✓ Normalized to: {normalized_hotkey}")
                    # Clear the previous lines and update display
                    print(f"\033[2A\033[K", end="")  # Move up 2 lines and clear
                else:
                    self.show_error("Invalid hotkey format. Please try again.")
                    
            except KeyboardInterrupt:
                print("\\n\\nCancelled hotkey setup. Returning to main menu...")
                return None
            except Exception as e:
                self.show_error(f"An error occurred: {e}")
    
    def normalize_hotkey_input(self, user_input: str) -> Optional[str]:

        if not user_input:
            return None
        
        # Handle common input formats
        normalized = user_input.strip().lower()
        
        # Handle ^ notation (e.g., ^E for Ctrl+E)
        if normalized.startswith('^') and len(normalized) == 2:
            key = normalized[1]
            return f"ctrl+{key}"
        
        # Handle combinations with ^ notation (e.g., ^shift+e)
        if '^' in normalized:
            normalized = normalized.replace('^', 'ctrl+')
        
        # Handle common separators
        normalized = normalized.replace(' ', '').replace('_', '+').replace('-', '+')
        
        # Handle common key name variations
        replacements = {
            'control': 'ctrl',
            'ctrl+control': 'ctrl',  # Avoid duplication
            'option': 'alt',
            'cmd': 'ctrl',  # On Windows, treat cmd as ctrl
            'command': 'ctrl',
            'return': 'enter',
            'escape': 'esc',
            'del': 'delete'
        }
        
        for old, new in replacements.items():
            normalized = normalized.replace(old, new)
        
        # Remove duplicate modifiers
        parts = normalized.split('+')
        seen_modifiers = set()
        clean_parts = []
        
        for part in parts:
            if part in ['ctrl', 'shift', 'alt']:
                if part not in seen_modifiers:
                    seen_modifiers.add(part)
                    clean_parts.append(part)
            else:
                clean_parts.append(part)
        
        return '+'.join(clean_parts) if len(clean_parts) >= 2 else None

    def validate_hotkey(self, hotkey: str) -> bool:

        if not hotkey:
            return False
        
        # Split by '+' and check each part
        parts = [part.strip() for part in hotkey.split('+')]
        
        if len(parts) < 2:
            return False
        
        valid_modifiers = ['ctrl', 'shift', 'alt']
        valid_keys = list('abcdefghijklmnopqrstuvwxyz') + \
                    [f'f{i}' for i in range(1, 13)] + \
                    ['esc', 'space', 'enter', 'tab', 'delete', 'backspace']
        
        # Check if at least one modifier is present
        has_modifier = any(part in valid_modifiers for part in parts[:-1])
        if not has_modifier:
            return False
        
        # Check if the last part is a valid key
        if parts[-1] not in valid_keys:
            return False
        
        # Check if all parts except the last are valid modifiers
        for part in parts[:-1]:
            if part not in valid_modifiers:
                return False
        
        return True
    
    def show_success(self, message: str):
        print(f"\n✓ SUCCESS: {message}")
    
    def show_error(self, message: str):
        print(f"\n✗ ERROR: {message}")
    
    def show_info(self, message: str):
        print(f"\nℹ INFO: {message}")
    
    def show_warning(self, message: str):
        print(f"\n⚠ WARNING: {message}")
    
    def wait_for_enter(self):
        input("\nPress Enter to continue...")
    
    def confirm_action(self, action: str) -> bool:

        while True:
            try:
                response = input(f"\nAre you sure you want to {action}? (y/n): ").strip().lower()
                if response in ['y', 'yes']:
                    return True
                elif response in ['n', 'no']:
                    return False
                else:
                    print("Please enter 'y' for yes or 'n' for no.")
            except KeyboardInterrupt:
                return False
    
    def show_loading(self, message: str):
        print(f"\n⏳ {message}...")
    
    def show_progress(self, message: str, progress: int = None):
        if progress is not None:
            print(f"\r⏳ {message}... {progress}%", end="", flush=True)
        else:
            print(f"\r⏳ {message}...", end="", flush=True)
