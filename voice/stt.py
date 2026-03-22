# voice/stt.py
import queue
import sounddevice as sd
import json
from vosk import Model, KaldiRecognizer
import os
import time
import numpy as np

MODEL_PATH = "models/vosk-ru"
DEFAULT_SAMPLE_RATES = [16000, 22050, 44100]
TRIGGER_WORD = "джарвис"

q = queue.Queue()


def callback(indata, frames, time, status):
    if status:
        print(f"⚠️ STT status: {status}")
    q.put(bytes(indata))


class SpeechToText:
    def __init__(self, device=None):
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Vosk model not found: {MODEL_PATH}")

        self.model = Model(MODEL_PATH)
        self.device = device if device is not None else self._find_working_mic()
        self.sample_rate = self._detect_sample_rate()

        print(f"🎤 Используется микрофон: {sd.query_devices(self.device)['name']}")
        print(f"🔊 Подобранная частота: {self.sample_rate} Hz")

        self.rec = KaldiRecognizer(self.model, self.sample_rate)

    def _find_working_mic(self):
        """Автоматически находит рабочий микрофон"""
        devices = sd.query_devices()
        for idx, dev in enumerate(devices):
            if dev['max_input_channels'] > 0 and "переназначение" not in dev['name'].lower():
                return idx
        raise RuntimeError("❌ Не найден рабочий микрофон!")

    def _detect_sample_rate(self):
        """Подбирает рабочую частоту микрофона"""
        for rate in DEFAULT_SAMPLE_RATES:
            try:
                with sd.InputStream(device=self.device, channels=1, samplerate=rate):
                    return rate
            except Exception:
                continue
        raise RuntimeError("❌ Не удалось подобрать частоту микрофона")

    def listen(self, seconds=4) -> str:
        """Слушает N секунд и возвращает текст"""
        # Очистка очереди
        while not q.empty():
            q.get_nowait()

        self.rec.Reset()
        print("🎧 Слушаю...")

        try:
            with sd.RawInputStream(
                samplerate=self.sample_rate,
                blocksize=8000,
                device=self.device,
                dtype="int16",
                channels=1,
                callback=callback
            ):
                sd.sleep(int(seconds * 1000))
        except Exception as e:
            print(f"❌ Ошибка записи: {e}")
            return ""

        text_parts = []
        while not q.empty():
            data = q.get()
            if self.rec.AcceptWaveform(data):
                res = json.loads(self.rec.Result())
                if res.get("text"):
                    text_parts.append(res["text"])

        final_res = json.loads(self.rec.FinalResult())
        if final_res.get("text"):
            text_parts.append(final_res["text"])

        text = " ".join(text_parts).strip()
        if len(text) < 2:
            print("⚠️ Звук не распознан")
            return ""
        return text

    def listen_with_audio(self, seconds=4):
        """
        🆕 Слушает N секунд и возвращает (текст, аудио)
        Используется для проверки голоса
        """
        # Очистка очереди
        while not q.empty():
            q.get_nowait()

        self.rec.Reset()
        print("🎧 Слушаю с записью аудио...")

        audio_chunks = []

        try:
            with sd.RawInputStream(
                samplerate=self.sample_rate,
                blocksize=8000,
                device=self.device,
                dtype="int16",
                channels=1,
                callback=callback
            ):
                start_time = time.time()
                
                while time.time() - start_time < seconds:
                    if not q.empty():
                        data = q.get()
                        audio_chunks.append(np.frombuffer(data, dtype=np.int16))
                        self.rec.AcceptWaveform(data)
                    time.sleep(0.01)
                    
        except Exception as e:
            print(f"❌ Ошибка записи: {e}")
            return "", None

        # Собираем текст
        text_parts = []
        while not q.empty():
            data = q.get()
            audio_chunks.append(np.frombuffer(data, dtype=np.int16))
            if self.rec.AcceptWaveform(data):
                res = json.loads(self.rec.Result())
                if res.get("text"):
                    text_parts.append(res["text"])

        final_res = json.loads(self.rec.FinalResult())
        if final_res.get("text"):
            text_parts.append(final_res["text"])

        text = " ".join(text_parts).strip()
        
        # Собираем аудио
        audio = np.concatenate(audio_chunks) if audio_chunks else None
        
        return text, audio

    def listen_for_trigger(self, timeout=None):
        """Слушает слово активации"""
        # Очистка очереди
        while not q.empty():
            q.get_nowait()

        self.rec.Reset()
        start_time = time.time()

        with sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=8000,
            device=self.device,
            dtype="int16",
            channels=1,
            callback=callback
        ):
            while True:
                if timeout and (time.time() - start_time) > timeout:
                    return False

                while not q.empty():
                    data = q.get()
                    if self.rec.AcceptWaveform(data):
                        res = json.loads(self.rec.Result())
                        text = res.get("text", "").lower()
                        if TRIGGER_WORD in text:
                            print(f"✅ Слово '{TRIGGER_WORD}' распознано!")
                            # Очистка очереди после срабатывания
                            while not q.empty():
                                q.get_nowait()
                            return True

                sd.sleep(50)