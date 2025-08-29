import threading
import json

from utils import get_timestamp, print_message

from log import Log, Record
from constants import DEFAULT_LOG_MODE, LOG_DIR

class InputLogger(threading.Thread):
    

    def __init__(self, time_interval=10, log_format='json'):
        threading.Thread.__init__(self)
        self._stop_event = threading.Event()
        self.interval = time_interval
        self.log = Log()
        self.save_timer = None
        self.log_format = log_format  # 'json', 'txt', or 'both'


    def add_record(self, button, is_on_press, coordinates=[0.0,0.0]):
        ts = get_timestamp()
        record = Record(timestamp=ts, button=button, is_on_press=is_on_press, coordinates=coordinates)
        self.log.append_log(record)


    def save_log_every_timeframe(self, filename, mode=None):
        if self._stop_event.is_set():
            return
        self.save_timer = threading.Timer(self.interval, self.save_log_every_timeframe, [filename, mode])
        self.save_timer.start()
        # Determine which formats to save
        fmt = mode if mode else self.log_format
        if fmt == 'json':
            self.save_log(LOG_DIR + filename, 'json')
        elif fmt == 'txt':
            self.save_log(LOG_DIR + 'textfile/' + filename, 'text')
        elif fmt == 'both':
            self.save_log(LOG_DIR + filename, 'json')
            self.save_log(LOG_DIR + 'textfile/' + filename, 'text')


    def stop_logging(self):
        """Stop the logger and save final log"""
        self._stop_event.set()
        if self.save_timer:
            self.save_timer.cancel()
        # Save any remaining logs
        if self.log.records:
            ts = get_timestamp()
            fmt = self.log_format
            if fmt == 'json':
                filename = self.generate_filename(ts, "final_log", 'json')
                self.save_log(LOG_DIR + filename, 'json')
            elif fmt == 'txt':
                filename = self.generate_filename(ts, "final_log", 'text')
                self.save_log(LOG_DIR + 'textfile/' + filename, 'text')
            elif fmt == 'both':
                filename_json = self.generate_filename(ts, "final_log", 'json')
                filename_txt = self.generate_filename(ts, "final_log", 'text')
                self.save_log(LOG_DIR + filename_json, 'json')
                self.save_log(LOG_DIR + 'textfile/' + filename_txt, 'text')


    def save_log(self, filename, mode=DEFAULT_LOG_MODE):
        ts = get_timestamp()
        if mode == 'json':
            filename = self.generate_filename(ts, filename, mode)
            self.save_json(filename)
            print_message("Save log to " + filename)
        elif mode == 'text':
            filename = self.generate_filename(ts, filename, mode)
            self.save_text(filename)
            print_message("Save log to " + filename)
        else:
            raise ValueError('No such log option')

        self.clear_buffer()


    def generate_filename(self, ts, filename, mode):
        if mode == 'json':
            extension = '.json'
        elif mode == 'text':
            extension = '.txt'
        else:
            raise ValueError('Option error for filename generation')

        filename = filename + '_' + ts + extension
        
        return filename


    def save_json(self, filename):
        with open(filename, 'w') as json_file:
            json.dump(self.log.to_json(), json_file)


    def save_text(self, filename):
        with open(filename, "w") as text_file:
            text_file.write(str(self.log))


    def clear_buffer(self):
        self.log = Log()