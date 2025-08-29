import os
import glob
import json
import datetime
from typing import List, Dict, Optional, Tuple
from utils import print_message
from constants import LOG_DIR, IMAGE_DIR, AUDIO_DIR

class FileManager:
    
    def __init__(self):
        self.supported_log_formats = ['.json', '.txt']
        self.supported_image_formats = ['.png', '.jpg', '.jpeg', '.bmp']
        self.supported_audio_formats = ['.wav', '.mp3', '.m4a', '.flac']
    
    def get_all_files(self) -> Dict[str, List[str]]:
        try:
            files = {
                'logs': self._get_files_by_extension(LOG_DIR, self.supported_log_formats),
                'images': self._get_files_by_extension(IMAGE_DIR, self.supported_image_formats),
                'audio': self._get_files_by_extension(AUDIO_DIR, self.supported_audio_formats)
            }
            
            # Sort all files by modification time (newest first)
            for category in files:
                files[category] = self._sort_files_by_date(files[category])
            
            return files
            
        except Exception as e:
            print_message(f"Error getting files: {e}")
            return {'logs': [], 'images': [], 'audio': []}
    
    def _get_files_by_extension(self, directory: str, extensions: List[str]) -> List[str]:
        files = []
        try:
            if not os.path.exists(directory):
                return files
            
            for ext in extensions:
                pattern = os.path.join(directory, f"*{ext}")
                files.extend(glob.glob(pattern))
            
            return files
            
        except Exception as e:
            print_message(f"Error getting files from {directory}: {e}")
            return []
    
    def _sort_files_by_date(self, files: List[str]) -> List[str]:
        try:
            return sorted(files, key=lambda x: os.path.getmtime(x), reverse=True)
        except Exception:
            return files
    
    def get_file_info(self, file_path: str) -> Optional[Dict[str, any]]:
        try:
            if not os.path.exists(file_path):
                return None
            
            stat = os.stat(file_path)
            
            info = {
                'path': file_path,
                'name': os.path.basename(file_path),
                'size': stat.st_size,
                'size_readable': self._format_file_size(stat.st_size),
                'created': datetime.datetime.fromtimestamp(stat.st_ctime),
                'modified': datetime.datetime.fromtimestamp(stat.st_mtime),
                'extension': os.path.splitext(file_path)[1].lower()
            }
            
            # Add content preview for supported formats
            if info['extension'] == '.json':
                info['preview'] = self._get_json_preview(file_path)
            elif info['extension'] == '.txt':
                info['preview'] = self._get_text_preview(file_path)
            
            return info
            
        except Exception as e:
            print_message(f"Error getting file info for {file_path}: {e}")
            return None
    
    def _format_file_size(self, size_bytes: int) -> str:
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        size = float(size_bytes)
        
        while size >= 1024.0 and i < len(size_names) - 1:
            size /= 1024.0
            i += 1
        
        return f"{size:.1f} {size_names[i]}"
    
    def _get_json_preview(self, file_path: str, max_records: int = 3) -> str:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, str):
                # If data is a JSON string, parse it again
                data = json.loads(data)
            
            if isinstance(data, dict) and 'records' in data:
                records = data['records']
                total_records = len(records)
                
                preview_lines = [f"Total records: {total_records}"]
                
                if records:
                    preview_lines.append("Sample records:")
                    for i, record in enumerate(records[:max_records]):
                        if isinstance(record, dict):
                            timestamp = record.get('timestamp', 'Unknown')
                            button = record.get('button', 'Unknown')
                            coords = record.get('coordinates', [0, 0])
                            preview_lines.append(f"  {i+1}. {timestamp} - {button} at {coords}")
                    
                    if total_records > max_records:
                        preview_lines.append(f"  ... and {total_records - max_records} more records")
                
                return "\\n".join(preview_lines)
            else:
                return f"JSON data: {str(data)[:200]}..."
                
        except Exception as e:
            return f"Error reading JSON: {e}"
    
    def _get_text_preview(self, file_path: str, max_lines: int = 5) -> str:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = []
                for i, line in enumerate(f):
                    if i >= max_lines:
                        break
                    lines.append(line.rstrip())
                
                preview = "\\n".join(lines)
                
                # Check if there are more lines
                remaining_lines = sum(1 for _ in f)
                if remaining_lines > 0:
                    preview += f"\\n... and {remaining_lines} more lines"
                
                return preview
                
        except Exception as e:
            return f"Error reading text file: {e}"
    
    def display_files(self, files: Dict[str, List[str]]) -> bool:
        try:
            total_files = sum(len(file_list) for file_list in files.values())
            
            if total_files == 0:
                print("\\n📁 No log files found.")
                print("\\nTo create log files, start logging from the main menu.")
                return False
            
            print(f"\\n📁 Found {total_files} files:")
            print("=" * 60)
            
            # Display logs
            if files['logs']:
                print(f"\\n📄 Log Files ({len(files['logs'])} files):")
                self._display_file_list(files['logs'], max_display=10)
            
            # Display images
            if files['images']:
                print(f"\\n🖼️  Image Files ({len(files['images'])} files):")
                self._display_file_list(files['images'], max_display=10)
            
            # Display audio
            if files['audio']:
                print(f"\\n🎵 Audio Files ({len(files['audio'])} files):")
                self._display_file_list(files['audio'], max_display=10)
            
            return True
            
        except Exception as e:
            print_message(f"Error displaying files: {e}")
            return False
    
    def _display_file_list(self, file_list: List[str], max_display: int = 10):

        try:
            displayed = 0
            for file_path in file_list:
                if displayed >= max_display:
                    remaining = len(file_list) - displayed
                    print(f"   ... and {remaining} more files")
                    break
                
                file_info = self.get_file_info(file_path)
                if file_info:
                    print(f"   • {file_info['name']}")
                    print(f"     Size: {file_info['size_readable']} | "
                          f"Modified: {file_info['modified'].strftime('%Y-%m-%d %H:%M:%S')}")
                    
                    if 'preview' in file_info and file_info['preview']:
                        # Show first line of preview
                        preview_line = file_info['preview'].split('\\n')[0]
                        if len(preview_line) > 80:
                            preview_line = preview_line[:77] + "..."
                        print(f"     Preview: {preview_line}")
                    
                    print()  # Empty line for readability
                
                displayed += 1
                
        except Exception as e:
            print_message(f"Error displaying file list: {e}")
    
    def delete_files(self, file_paths: List[str]) -> Tuple[int, int]:

        successful = 0
        failed = 0
        
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    successful += 1
                else:
                    failed += 1
            except Exception as e:
                print_message(f"Failed to delete {file_path}: {e}")
                failed += 1
        
        return successful, failed
    
    def clean_old_files(self, days_old: int = 30) -> Tuple[int, int]:

        try:
            cutoff_time = datetime.datetime.now() - datetime.timedelta(days=days_old)
            all_files = self.get_all_files()
            
            old_files = []
            for file_list in all_files.values():
                for file_path in file_list:
                    try:
                        if datetime.datetime.fromtimestamp(os.path.getmtime(file_path)) < cutoff_time:
                            old_files.append(file_path)
                    except Exception:
                        continue
            
            if old_files:
                return self.delete_files(old_files)
            else:
                return 0, 0
                
        except Exception as e:
            print_message(f"Error cleaning old files: {e}")
            return 0, 1
    
    def get_directory_sizes(self) -> Dict[str, int]:

        try:
            sizes = {}
            directories = {
                'logs': LOG_DIR,
                'images': IMAGE_DIR,
                'audio': AUDIO_DIR
            }
            
            for name, directory in directories.items():
                size = 0
                try:
                    if os.path.exists(directory):
                        for root, dirs, files in os.walk(directory):
                            for file in files:
                                file_path = os.path.join(root, file)
                                try:
                                    size += os.path.getsize(file_path)
                                except Exception:
                                    continue
                    sizes[name] = size
                except Exception:
                    sizes[name] = 0
            
            return sizes
            
        except Exception as e:
            print_message(f"Error getting directory sizes: {e}")
            return {'logs': 0, 'images': 0, 'audio': 0}
