from pynput import mouse

from utils import print_message
from input_logger import InputLogger
from constants import (MOUSE_LOG_INTERVAL, 
                    MOUSE_LOG_ON_PRESS, 
                    MOUSE_LOG_ON_RELEASE,
                    MOUSE_LOG_FILENAME,)

class MouseLogger(InputLogger):
    def __init__(self, log_format='json'):
        super().__init__(MOUSE_LOG_INTERVAL, log_format=log_format)
        
    
    def on_move(self, x, y):
        pass

    def on_scroll(self, x, y, dx, dy):
        pass

    def on_click(self, x, y, button, pressed):
        if(pressed == True and MOUSE_LOG_ON_PRESS):
            self.add_record(str(button), is_on_press=True, coordinates=[x, y])
        if(pressed == False and MOUSE_LOG_ON_RELEASE):
            self.add_record(str(button), is_on_press=False, coordinates=[x, y])
   
    def run(self):

        print_message("===== Start Recording Mouse Input =====")

        self.save_log_every_timeframe(MOUSE_LOG_FILENAME)
        
        mouse_listener = mouse.Listener(
            on_move=self.on_move,
            on_click=self.on_click,
            on_scroll=self.on_scroll
        )
        
        try:
            mouse_listener.start()
            
            # Wait for stop event
            while not self._stop_event.is_set():
                self._stop_event.wait(timeout=0.1)
            
        except Exception as e:
            print_message(f"Mouse logger error: {e}")
        finally:
            try:
                mouse_listener.stop()
            except:
                pass
            self.stop_logging()
            print_message("===== Mouse Input Recording Stopped =====")
