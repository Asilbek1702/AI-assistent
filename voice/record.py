import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wavfile
from config import SAMPLE_RATE, MIC_DEVICE, RECORD_SECONDS

def record_voice(duration=None):
    """Записывает голос с микрофона"""
    if duration is None:
        duration = RECORD_SECONDS
    
    sd.default.device = (MIC_DEVICE, None)
    
    print(f"🎤 Запись голоса ({duration} сек)...")
    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        blocking=True
    )
    print("✅ Запись завершена")
    
    return audio

def save_voice(audio, filepath):
    """Сохраняет аудио в файл"""
    wavfile.write(filepath, SAMPLE_RATE, audio)
    print(f"💾 Голос сохранён: {filepath}")

def record_and_save(filepath, duration=None):
    """Записывает и сохраняет голос владельца"""
    audio = record_voice(duration)
    save_voice(audio, filepath)
    return audio