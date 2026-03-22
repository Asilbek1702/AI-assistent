# core/timers.py
import threading


class TimerManager:
    def __init__(self, tts=None):
        self.tts = tts
        self._cancel_events: list[threading.Event] = []
        self._lock = threading.Lock()

    def start_timer(self, seconds: int, message: str):
        """Запускает отменяемый таймер."""
        cancel = threading.Event()

        def _run():
            cancelled = cancel.wait(timeout=seconds)
            if cancelled:
                return  # stop_all() отменил этот таймер
            print(f"⏰ {message}")
            if self.tts:
                self.tts.say(message)
            with self._lock:
                if cancel in self._cancel_events:
                    self._cancel_events.remove(cancel)

        with self._lock:
            self._cancel_events.append(cancel)

        threading.Thread(target=_run, daemon=True).start()

    def stop_all(self):
        """ИСПРАВЛЕНО: метод существует теперь.
        Отменяет все активные таймеры. Вызывается из jarvis.reset()."""
        with self._lock:
            for event in self._cancel_events:
                event.set()
            self._cancel_events.clear()
        print("⏹️ Все таймеры остановлены")
