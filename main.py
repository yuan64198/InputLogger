import sys
import time
import threading
from typing import Optional

from menu_system import MenuSystem
from hotkey_handler import HotkeyHandler
from console_mode import ConsoleDisplayMode
from logger_controller import LoggerController
from file_manager import FileManager
from utils import print_message

class InputLoggerApp:
    
    def __init__(self):
        self.menu = MenuSystem()
        self.hotkey_handler = None
        self.console_mode = ConsoleDisplayMode()
        self.logger_controller = LoggerController()
        self.file_manager = FileManager()
        
        self.is_running = False
        self.current_mode = None  # 'normal' or 'hidden'
        
        # Set up shutdown callback
        self.logger_controller.set_shutdown_callback(self._on_logger_shutdown)
    
    def run(self):
        """Main application loop"""
        from textfile_viewer import TextfileViewer
        textfile_viewer = TextfileViewer()
        try:
            self.console_mode.set_console_title("Input Logger v2.0")
            # Disable signal handlers initially to allow normal menu interaction
            self.logger_controller.disable_signal_handlers()
            while True:
                self.menu.clear_screen()
                self.menu.print_header()
                print("1. Start Logging")
                print("2. Clean Log Files")
                print("3. View Log Files")
                print("4. View Text Log Files")
                print("5. Exit")
                print()
                self.menu.print_separator()
                try:
                    choice = input("Enter your choice (1-5): ").strip()
                    if choice == '1':
                        self._handle_start_logging()
                    elif choice == '2':
                        self._handle_clean_files()
                    elif choice == '3':
                        self._handle_view_files()
                    elif choice == '4':
                        textfile_viewer.show_menu()
                    elif choice == '5':
                        self._handle_exit()
                        break
                    else:
                        self.menu.show_error("Invalid choice. Please select 1-5.")
                        self.menu.wait_for_enter()
                except KeyboardInterrupt:
                    self.menu.show_info("Application interrupted by user")
                    self._handle_exit()
                    break
        except Exception as e:
            self.menu.show_error(f"Unexpected error: {e}")
            self._handle_exit()
    
    def _handle_start_logging(self):
        try:
            # If already running, show warning
            if self.is_running:
                self.menu.show_warning("Logging is already active!")
                self.menu.wait_for_enter()
                return

            # Ask for log format
            self.menu.clear_screen()
            self.menu.print_header("Select Log Format")
            print("1. JSON log files (default)")
            print("2. Text log files")
            print("3. Both JSON and Text log files")
            print()
            self.menu.print_separator()
            log_format = 'json'
            while True:
                choice = input("Save logs as (1-3): ").strip()
                if choice == '1' or choice == '':
                    log_format = 'json'
                    break
                elif choice == '2':
                    log_format = 'txt'
                    break
                elif choice == '3':
                    log_format = 'both'
                    break
                else:
                    self.menu.show_error("Invalid choice. Please select 1, 2, or 3.")

            # Show mode selection menu
            mode_choice = self.menu.show_mode_menu()

            if mode_choice == 0:  # Return to main menu (Ctrl+C)
                return
            elif mode_choice == 1:  # Normal mode
                self._start_normal_mode(log_format)
            elif mode_choice == 2:  # Hidden mode
                self._start_hidden_mode(log_format)

        except Exception as e:
            self.menu.show_error(f"Error starting logging: {e}")
            self.menu.wait_for_enter()
    
    def _start_normal_mode(self, log_format):
        """Start logging in normal mode"""
        try:
            self.current_mode = 'normal'
            self.menu.clear_screen()
            self.menu.print_header("Normal Mode - Starting Loggers")
            self.menu.show_loading("Initializing loggers")
            self.logger_controller.enable_signal_handlers()
            if self.logger_controller.start_loggers(log_format=log_format):
                self.is_running = True
                print("\n" + "="*60)
                print("🟢 LOGGING ACTIVE - Normal Mode")
                print("="*60)
                print("\n📊 Logging Status:")
                status = self.logger_controller.get_logger_status()
                for logger_name, is_active in status.items():
                    status_icon = "✅" if is_active else "❌"
                    print(f"   {status_icon} {logger_name.capitalize()} Logger")
                print("\n🛑 To stop logging: Press Ctrl+C")
                print("\n💾 Log files are auto-saved every 30 seconds")
                print("📁 Check the './log/', './img/', and './audio/' directories")
                print("\n" + "="*60)
                try:
                    while self.logger_controller.is_any_logger_running():
                        time.sleep(1)
                except KeyboardInterrupt:
                    print("\n\n⏹️  Stopping loggers...")
                    self.logger_controller.stop_all_loggers()
                self.menu.show_success("Logging session completed")
            else:
                self.menu.show_error("Failed to start loggers")
            self.menu.wait_for_enter()
        except Exception as e:
            self.menu.show_error(f"Error in normal mode: {e}")
            self.menu.wait_for_enter()
        finally:
            self.logger_controller.disable_signal_handlers()
            self._cleanup_session()
    
    def _start_hidden_mode(self, log_format):
        """Start logging in hidden mode with custom hotkey"""
        try:
            self.logger_controller.disable_signal_handlers()
            hotkey = self.menu.show_hotkey_setup()
            if not hotkey:
                return  # User cancelled
            self.current_mode = 'hidden'
            self.hotkey_handler = HotkeyHandler(stop_callback=self._stop_hidden_mode)
            if not self.hotkey_handler.register_hotkey(hotkey):
                self.menu.show_error(f"Failed to register hotkey: {hotkey}")
                self.menu.wait_for_enter()
                return
            self.menu.clear_screen()
            self.menu.print_header("Hidden Mode - Starting Loggers")
            self.menu.show_loading("Initializing loggers")
            if self.logger_controller.start_loggers(log_format=log_format):
                self.is_running = True
                if self.hotkey_handler.start_monitoring():
                    print("\n" + "="*60)
                    print("🟢 LOGGING ACTIVE - Hidden Mode")
                    print("="*60)
                    print("\nLogging Status:")
                    status = self.logger_controller.get_logger_status()
                    for logger_name, is_active in status.items():
                        status_icon = "✅" if is_active else "❌"
                        print(f"   {status_icon} {logger_name.capitalize()} Logger")
                    print(f"\n🔑 Stop Hotkey: {hotkey}")
                    print("\n⚠️  WARNING: Application will now run hidden!")
                    print("   Use your hotkey combination to stop logging.")
                    print("\n💾 Log files are auto-saved every 30 seconds")
                    print("📁 Check the './log/', './img/', and './audio/' directories")
                    print("\n🕐 Hiding console in 5 seconds...")
                    print("="*60)
                    for i in range(5, 0, -1):
                        print(f"\r⏰ Hiding in {i} seconds...", end="", flush=True)
                        time.sleep(1)
                    self.console_mode.hide_console()
                    try:
                        while self.logger_controller.is_any_logger_running():
                            time.sleep(1)
                    except KeyboardInterrupt:
                        self._stop_hidden_mode()
                else:
                    self.menu.show_error("Failed to start hotkey monitoring")
                    self.menu.wait_for_enter()
            else:
                self.menu.show_error("Failed to start loggers")
                self.menu.wait_for_enter()
        except Exception as e:
            self.menu.show_error(f"Error in hidden mode: {e}")
            self.menu.wait_for_enter()
        finally:
            self._cleanup_session()
    
    def _stop_hidden_mode(self):
        try:
            # Show console first
            self.console_mode.show_console()
            self.console_mode.bring_to_front()
            
            print("\\n\\n🔑 Hotkey detected! Stopping hidden mode logging...")
            
            # Stop all loggers
            self.logger_controller.stop_all_loggers()
            
            print("✅ Hidden mode logging stopped successfully")
            
        except Exception as e:
            print(f"Error stopping hidden mode: {e}")
    
    def _handle_clean_files(self):
        """Handle the clean files menu option"""
        try:
            self.menu.clear_screen()
            self.menu.print_header("Clean Log Files")
            
            # Show current files
            files = self.file_manager.get_all_files()
            total_files = sum(len(file_list) for file_list in files.values())
            
            if total_files == 0:
                self.menu.show_info("No log files found to clean")
                self.menu.wait_for_enter()
                return
            
            # Show directory sizes
            sizes = self.file_manager.get_directory_sizes()
            total_size = sum(sizes.values())
            
            print(f"📁 Current Files Summary:")
            print(f"   • Log files: {len(files['logs'])} files")
            print(f"   • Image files: {len(files['images'])} files") 
            print(f"   • Audio files: {len(files['audio'])} files")
            print(f"   • Total size: {self.file_manager._format_file_size(total_size)}")
            
            # Confirm deletion
            if self.menu.confirm_action("delete ALL log files"):
                self.menu.show_loading("Deleting files")
                
                if self.logger_controller.clean_log_files():
                    self.menu.show_success(f"Successfully cleaned {total_files} files")
                else:
                    self.menu.show_warning("Some files could not be deleted")
            else:
                self.menu.show_info("File cleaning cancelled")
            
            self.menu.wait_for_enter()
            
        except Exception as e:
            self.menu.show_error(f"Error cleaning files: {e}")
            self.menu.wait_for_enter()
    
    def _handle_view_files(self):
        from textfile_viewer import TextfileViewer
        textfile_viewer = TextfileViewer()
        try:
            self.menu.clear_screen()
            self.menu.print_header("View Log Files")
            print("1. View JSON log files")
            print("2. View Text log files")
            print("3. Back to main menu")
            self.menu.print_separator()
            while True:
                choice = input("Enter your choice (1-3): ").strip()
                if choice == '1':
                    files = self.file_manager.get_all_files()
                    if not self.file_manager.display_files({'logs': files['logs'], 'images': [], 'audio': []}):
                        self.menu.wait_for_enter()
                    else:
                        self.menu.wait_for_enter()
                    break
                elif choice == '2':
                    textfile_viewer.show_menu()
                    break
                elif choice == '3':
                    return
                else:
                    self.menu.show_error("Invalid choice. Please select 1, 2, or 3.")
        except Exception as e:
            self.menu.show_error(f"Error viewing files: {e}")
            self.menu.wait_for_enter()
    
    def _handle_exit(self):
        try:
            if self.is_running:
                self.menu.show_info("Stopping active logging session...")
                self.logger_controller.stop_all_loggers()
            
            self.menu.show_info("Thank you for using Input Logger!")
            
        except Exception as e:
            self.menu.show_error(f"Error during exit: {e}")
        finally:
            self._cleanup_session()
    
    def _cleanup_session(self):
        try:
            self.is_running = False
            self.current_mode = None
            
            # Stop hotkey monitoring
            if self.hotkey_handler:
                self.hotkey_handler.stop_monitoring()
                self.hotkey_handler = None
            
            # Ensure console is visible
            if self.console_mode.is_hidden:
                self.console_mode.show_console()
            
        except Exception as e:
            print_message(f"Error during cleanup: {e}")
    
    def _on_logger_shutdown(self):
        """Callback when loggers are shut down"""
        try:
            self.is_running = False
            
            # Show console if hidden
            if self.current_mode == 'hidden':
                self.console_mode.show_console()
            
        except Exception as e:
            print_message(f"Error in shutdown callback: {e}")


def main():
    try:
        app = InputLoggerApp()
        app.run()
        
    except KeyboardInterrupt:
        print("\\n\\nApplication terminated by user")
    except Exception as e:
        print(f"\\nFatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()