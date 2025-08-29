import threading

import pyscreenshot as ImageGrab
from PIL import Image

from utils import get_timestamp, print_message
from constants import (IMAGE_DIR, 
                    SCREENSHOT_INTERVAL,
                    SCREENSHOT_FILENAME,
                    IMAGE_WIDTH, 
                    IMAGE_RESIZE)


class ScreenshotLogger(threading.Thread):
    def __init__(self, log_format='json'):
        threading.Thread.__init__(self)
        self._stop_event = threading.Event()
        self.screenshot_timer = None
        self.log_format = log_format


    def take_screenshot(self):
        screenshot = self.get_image()
        self.save_image(screenshot)
        

    
    def take_screenshot_every_timeframe(self):
        if self._stop_event.is_set():
            return
        self.screenshot_timer = threading.Timer(SCREENSHOT_INTERVAL, self.take_screenshot_every_timeframe)
        self.screenshot_timer.start()
        self.take_screenshot()
    
    def stop_logging(self):
        """Stop the screenshot logger"""
        self._stop_event.set()
        if self.screenshot_timer:
            self.screenshot_timer.cancel()


    def save_image(self, screenshot):
        filename = SCREENSHOT_FILENAME + "_" + get_timestamp() + ".png"
        if IMAGE_RESIZE:
            screenshot = self.resize_image(screenshot)
        screenshot.save(IMAGE_DIR+filename)

        print_message("Save Screenshot to " + IMAGE_DIR+filename)



    def get_image(self):
        screenshot = ImageGrab.grab()
        return screenshot


    def resize_image(self, im):
        width = IMAGE_WIDTH
        width_ratio = (width/float(im.size[0]))
        height = int((float(im.size[1])*float(width_ratio)))
        im = im.resize((width,height), Image.ANTIALIAS)
        return im


    def run(self):
        try:
            print_message("===== Start Recording Screenshot =====")
            self.take_screenshot_every_timeframe()
            
            # Wait for stop event
            while not self._stop_event.is_set():
                self._stop_event.wait(timeout=1.0)
                
        except Exception as e:
            print_message(f"Screenshot logger error: {e}")
        finally:
            self.stop_logging()
            print_message("===== Screenshot Recording Stopped =====")

