# setup_voice.py
"""
ПРАВИЛЬНАЯ запись образца голоса владельца
Использует те же параметры, что и STT
"""

from voice.stt import SpeechToText
import sounddevice as sd
import scipy.io.wavfile as wavfile
from config import OWNER_VOICE_PATH
import os
import time

def record_owner_voice():
    """Записывает голос с ТЕМИ ЖЕ параметрами, что и STT"""
    
    print("=" * 70)
    print("🎤 НАСТРОЙКА ОБРАЗЦА ГОЛОСА ВЛАДЕЛЬЦА")
    print("=" * 70)
    print("\n📋 Сейчас нужно записать образец ТВОЕГО голоса.")
    print("   Это нужно для распознавания владельца.")
    print("\n⚠️ ВАЖНО:")
    print("   ✅ Говори ГРОМКО и ЧЁТКО")
    print("   ✅ Используй ОБЫЧНЫЙ темп речи (как будешь давать команды)")
    print("   ✅ Запись будет 10 секунд")
    print("   ✅ Говори БЕЗ пауз, одну фразу за другой")
    print("\n📝 Произнеси ВСЕ эти фразы подряд:")
    print("   1. Джарвис, это мой голос")
    print("   2. Который час?")
    print("   3. Открой браузер")
    print("   4. Какая погода?")
    print("   5. Включи музыку")
    print("   6. Отправь сообщение")
    print("\n💡 Совет: Говори так, как обычно разговариваешь с Джарвисом")
    print("\n⏰ Запись начнётся через 3 секунды...")
    
    for i in range(3, 0, -1):
        print(f"\n   {i}...", end='', flush=True)
        time.sleep(1)
    
    print("\n\n🔴 ГОВОРИ СЕЙЧАС! (10 секунд)")
    print("=" * 70)
    
    # Инициализируем STT чтобы узнать параметры
    print("\n🔧 Инициализация микрофона...")
    stt = SpeechToText()
    
    print(f"✅ Микрофон: {sd.query_devices(stt.device)['name']}")
    print(f"✅ Частота: {stt.sample_rate} Hz")
    print(f"\n🎤 ЗАПИСЬ НАЧАЛАСЬ!\n")
    
    # Записываем с ТЕМИ ЖЕ параметрами
    duration = 10  # 10 секунд
    
    audio = sd.rec(
        int(duration * stt.sample_rate),
        samplerate=stt.sample_rate,
        channels=1,
        device=stt.device,
        dtype='int16',
        blocking=True
    )
    
    print("\n" + "=" * 70)
    print("✅ Запись завершена!")
    print("=" * 70)
    
    # Сохраняем
    os.makedirs(os.path.dirname(OWNER_VOICE_PATH), exist_ok=True)
    wavfile.write(OWNER_VOICE_PATH, stt.sample_rate, audio)
    
    print(f"\n💾 ОБРАЗЕЦ ГОЛОСА СОХРАНЁН")
    print(f"{'=' * 70}")
    print(f"📁 Путь: {OWNER_VOICE_PATH}")
    print(f"🎤 Микрофон: {sd.query_devices(stt.device)['name']}")
    print(f"🔊 Частота: {stt.sample_rate} Hz")
    print(f"⏱️ Длительность: {duration} секунд")
    print(f"📊 Размер файла: {os.path.getsize(OWNER_VOICE_PATH) / 1024:.1f} KB")
    print(f"{'=' * 70}")
    print("\n✅ Настройка завершена!")
    print("\n🚀 Следующие шаги:")
    print("   1. Установи порог в config.py: VOICE_THRESHOLD = 0.35")
    print("   2. Запусти: python main.py")
    print("   3. Тестируй команды!\n")

if __name__ == "__main__":
    try:
        record_owner_voice()
    except KeyboardInterrupt:
        print("\n\n❌ Запись отменена")
    except Exception as e:
        print(f"\n\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()