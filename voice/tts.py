# voice/tts.py
"""
Text-to-Speech с неблокирующей очередью.

Проблема старой версии: engine.runAndWait() блокировал весь поток на время
произношения. Если Jarvis говорил длинный ответ — новые голосовые команды
просто терялись.

Решение: TTS работает в отдельном потоке. say() кладёт текст в очередь
и возвращается мгновенно. stop() очищает очередь и прерывает текущую фразу.
"""

import pyttsx3
import threading
import queue


class TTS:
    def __init__(self):
        self._queue: queue.Queue[str | None] = queue.Queue()
        self._stop_event = threading.Event()
        self._engine = None

        # Запускаем движок в отдельном потоке (pyttsx3 требует один поток)
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()

    # ── Публичный интерфейс ───────────────────────────────

    def say(self, text: str):
        """Добавляет текст в очередь. Возвращается немедленно."""
        if text and text.strip():
            self._queue.put(text.strip())

    def stop(self):
        """Очищает очередь и прерывает текущую фразу."""
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break
        self._stop_event.set()

    def set_rate(self, rate: int):
        self._queue.put(("__rate__", rate))

    def set_volume(self, volume: float):
        self._queue.put(("__volume__", max(0.0, min(1.0, volume))))

    # ── Внутренний воркер ─────────────────────────────────

    def _worker(self):
        self._engine = pyttsx3.init()
        self._setup_voice()
        self._engine.setProperty("rate", 150)
        self._engine.setProperty("volume", 1.0)

        while True:
            item = self._queue.get()

            if item is None:  # сигнал завершения
                break

            # Команды настройки
            if isinstance(item, tuple):
                cmd, val = item
                if cmd == "__rate__":
                    self._engine.setProperty("rate", val)
                elif cmd == "__volume__":
                    self._engine.setProperty("volume", val)
                continue

            # Сброс флага прерывания
            self._stop_event.clear()

            try:
                self._engine.say(item)
                self._engine.startLoop(False)

                # Итерируем вручную чтобы можно было прервать
                while self._engine.isBusy():
                    if self._stop_event.is_set():
                        self._engine.stop()
                        break
                    self._engine.iterate()

                self._engine.endLoop()
            except Exception as e:
                print(f"❌ Ошибка TTS: {e}")
                # Пересоздаём движок после ошибки
                try:
                    self._engine = pyttsx3.init()
                    self._setup_voice()
                except Exception:
                    pass

    def _setup_voice(self):
        """Выбирает мужской голос с приоритетом русского."""
        voices = self._engine.getProperty("voices")
        if not voices:
            return

        male_kw   = ["pavel", "yuriy", "maxim", "david", "mark", "george", "male"]
        female_kw = ["irina", "zira", "female", "elena", "anna", "hazel"]

        chosen = None

        # 1. Русский мужской
        for v in voices:
            name = v.name.lower()
            if any(k in name for k in male_kw) and not any(k in name for k in female_kw):
                if any("ru" in str(l).lower() for l in v.languages):
                    chosen = v
                    break

        # 2. Любой мужской
        if not chosen:
            for v in voices:
                name = v.name.lower()
                if any(k in name for k in male_kw) and not any(k in name for k in female_kw):
                    chosen = v
                    break

        # 3. Первый русский
        if not chosen:
            for v in voices:
                if any("ru" in str(l).lower() for l in v.languages):
                    chosen = v
                    break

        if not chosen:
            chosen = voices[0]

        self._engine.setProperty("voice", chosen.id)
        print(f"🗣️ Голос: {chosen.name}")

    def shutdown(self):
        """Корректное завершение — дождаться конца текущей фразы."""
        self._queue.put(None)
        self._thread.join(timeout=5)
