# core/timers.py
import threading
import time


class TimerManager:
    def __init__(self, tts=None):
        self.tts = tts
        self.timers = []

    def start_timer(self, seconds: int, message: str):
        """Запускает таймер"""
        def timer_thread():
            time.sleep(seconds)
            print(f"⏰ {message}")
            if self.tts:
                self.tts.say(message)

        thread = threading.Thread(target=timer_thread, daemon=True)
        thread.start()
        self.timers.append(thread)