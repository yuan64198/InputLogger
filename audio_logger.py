import wave
import threading

import pyaudio

from utils import get_timestamp, print_message
from constants import (AUDIO_LOG_FILENAME,
                    AUDIO_LOG_INTERVAL, 
                    CHUNK, 
                    NUM_CHANNEL, 
                    FS,
                    AUDIO_DIR,)



class AudioLogger(threading.Thread):
    def __init__(self, log_format='json'):
        threading.Thread.__init__(self)
        self._stop_event = threading.Event()
        self.frames = []
        self.stream = None
        self.audio = None
        self.log_format = log_format
    

    def save_audio_every_timeframe(self):
        try:
            while not self._stop_event.is_set():
                self.read_audio()
                if not self._stop_event.is_set():
                    self.save_audio()
                    self.clear_buffer()
        except Exception as e:
            print_message(f"Audio logging error: {e}")


    def read_audio(self):
        try:
            for _ in range(0, int(FS / CHUNK * AUDIO_LOG_INTERVAL)):
                if self._stop_event.is_set():
                    break
                data = self.stream.read(CHUNK)
                self.frames.append(data)
        except Exception as e:
            print_message(f"Audio read error: {e}")
    
    def stop_logging(self):  # for audio
        self._stop_event.set()
        try:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            if self.audio:
                self.audio.terminate()
        except Exception as e:
            print_message(f"Error stopping audio logger: {e}")


    def save_audio(self):
        if not self.frames:
            return
        filename = AUDIO_LOG_FILENAME + "_" + get_timestamp() + ".wav"
        try:
            wf = wave.open(AUDIO_DIR+filename, 'wb')
            wf.setnchannels(NUM_CHANNEL)
            wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
            wf.setframerate(FS)
            wf.writeframes(b''.join(self.frames))
            wf.close()
            print_message("Save audio file to " + AUDIO_DIR+filename)
        except Exception as e:
            print_message(f"Error saving audio: {e}")

    def clear_buffer(self):
        self.frames = []

    def run(self):
        try:
            print_message("===== Start Recording Audio =====")
            
            # Initialize audio
            self.audio = pyaudio.PyAudio()
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=NUM_CHANNEL,
                rate=FS,
                frames_per_buffer=CHUNK,
                input=True
            )
            
            self.save_audio_every_timeframe()
            
        except Exception as e:
            print_message(f"Audio logger error: {e}")
        finally:
            self.stop_logging()
            print_message("===== Audio Recording Stopped =====")