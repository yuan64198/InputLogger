import os
import sys
import glob
import subprocess
from constants import LOG_DIR
from utils import print_message

TEXTFILE_DIR = os.path.join(LOG_DIR, 'textfile')

class TextfileViewer:
    def __init__(self):
        os.makedirs(TEXTFILE_DIR, exist_ok=True)

    def list_textfiles(self):
        files = glob.glob(os.path.join(TEXTFILE_DIR, '*.txt'))
        files.sort(key=os.path.getmtime, reverse=True)
        return files

    def show_menu(self):
        while True:
            self.clear_screen()
            print("="*50)
            print("=== View Text Log Files ===")
            print("="*50)
            print("1. Open a text log file (choose from list)")
            print("2. Display the entire text log file here")
            print("3. Back to main menu")
            print()
            files = self.list_textfiles()
            if not files:
                print("No .txt log files found in ./log/textfile/")
                input("Press Enter to return to main menu...")
                return
            try:
                choice = input("Enter your choice (1-3): ").strip()
                if choice == '1':
                    self.open_file_menu(files)
                elif choice == '2':
                    self.display_file_menu(files)
                elif choice == '3':
                    return
                else:
                    print("Invalid choice. Please enter 1, 2, or 3.")
                    input("Press Enter to continue...")
            except KeyboardInterrupt:
                print("\nReturning to main menu...")
                return

    def open_file_menu(self, files):
        self.clear_screen()
        print("Select a file to open in your default text editor:")
        for idx, file in enumerate(files, 1):
            print(f"{idx}. {os.path.basename(file)}")
        print(f"{len(files)+1}. Back")
        try:
            choice = int(input("Enter file number: ").strip())
            if 1 <= choice <= len(files):
                self.open_in_editor(files[choice-1])
            else:
                return
        except Exception:
            print("Invalid input.")
            input("Press Enter to continue...")

    def display_file_menu(self, files):
        self.clear_screen()
        print("Select a file to display:")
        for idx, file in enumerate(files, 1):
            print(f"{idx}. {os.path.basename(file)}")
        print(f"{len(files)+1}. Back")
        try:
            choice = int(input("Enter file number: ").strip())
            if 1 <= choice <= len(files):
                self.display_file(files[choice-1])
            else:
                return
        except Exception:
            print("Invalid input.")
            input("Press Enter to continue...")

    def open_in_editor(self, filepath):
        print_message(f"Opening {filepath} in default editor...")
        if sys.platform.startswith('win'):
            os.startfile(filepath)
        elif sys.platform.startswith('darwin'):
            subprocess.call(['open', filepath])
        else:
            subprocess.call(['xdg-open', filepath])
        input("Press Enter to return...")

    def display_file(self, filepath):
        self.clear_screen()
        print(f"=== {os.path.basename(filepath)} ===\n")
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                print(f.read())
        except Exception as e:
            print(f"Error reading file: {e}")
        print("\n" + "="*50)
        input("Press Enter to return...")

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
