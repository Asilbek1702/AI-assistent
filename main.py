# main.py
import sys
import os
import time
import signal
from datetime import datetime
from jarvis import Jarvis
from voice.stt import SpeechToText
from voice.tts import TTS
from voice.voice_check import verify_owner
from config import (
    JARVIS_NAME, 
    VOICE_VERIFICATION_ENABLED,
    MAX_FAILED_VERIFICATIONS
)
from voice.beep import beep
from ui.desktop_app import JarvisDesktopApp  # 🆕
import threading  # 🆕

COMMAND_LISTEN_SECONDS = 4
SILENCE_LIMIT = 3


# ═══════════════════════════════════════
# ЛОГИРОВАНИЕ В ФАЙЛ
# ═══════════════════════════════════════

class Logger:
    """Дублирует вывод в консоль и файл"""
    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, "a", encoding="utf-8")
    
    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.log.flush()
    
    def flush(self):
        self.terminal.flush()
        self.log.flush()


# Создаём папку для логов
os.makedirs("data", exist_ok=True)

# Перенаправляем вывод в файлы
sys.stdout = Logger("data/jarvis.log")
sys.stderr = Logger("data/jarvis_error.log")


# ═══════════════════════════════════════
# ПРОВЕРКА ИНТЕРНЕТА
# ═══════════════════════════════════════

def wait_for_internet(timeout=60):
    """Ждёт появления интернета"""
    import socket
    
    print("🌐 Проверка интернет-соединения...")
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            print("✅ Интернет доступен")
            return True
        except OSError:
            time.sleep(2)
    
    print("⚠️ Интернет недоступен")
    return False


# ═══════════════════════════════════════
# КОРРЕКТНОЕ ЗАВЕРШЕНИЕ
# ═══════════════════════════════════════

jarvis_instance = None
tts_instance = None
desktop_app = None

def signal_handler(sig, frame):
    """Обработчик сигнала завершения"""
    print("\n🛑 Получен сигнал завершения")
    print("🔴 Jarvis завершает работу...")
    
    if tts_instance:
        tts_instance.say("Система завершает работу")
        time.sleep(2)
    
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


# ═══════════════════════════════════════
# УВЕДОМЛЕНИЕ О ЗАПУСКЕ
# ═══════════════════════════════════════

def startup_notification(tts):
    """Уведомляет о запуске системы"""
    time.sleep(2)
    tts.say("Система Джарвис загружена и готова к работе")


# ═══════════════════════════════════════
# 🆕 ГОЛОСОВОЙ ЦИКЛ (в фоновом потоке)
# ═══════════════════════════════════════

def voice_loop(jarvis_instance, stt, tts_instance, desktop_app):
    """
    Голосовой цикл в фоновом потоке
    """
    print("🎤 Голосовой цикл запущен")
    
    failed_verifications = 0
    
    try:
        while True:
            # === ОЖИДАНИЕ СЛОВА АКТИВАЦИИ ===
            print(f"\n🎧 Слушаем слово активации '{JARVIS_NAME}'...")
            triggered = stt.listen_for_trigger(timeout=10)

            if not triggered:
                continue

            # Слово активации распознано
            jarvis_instance.wake_up()
            beep()
            print(f"✅ Jarvis активирован!")
            silent_count = 0
            failed_verifications = 0
            
            # Обновляем статус в UI
            if desktop_app:
                desktop_app.update_status(True)

            # === АКТИВНЫЙ РЕЖИМ КОМАНД ===
            while jarvis_instance.active:
                # Слушаем с записью аудио
                if VOICE_VERIFICATION_ENABLED:
                    text, audio = stt.listen_with_audio(seconds=COMMAND_LISTEN_SECONDS)
                else:
                    text = stt.listen(seconds=COMMAND_LISTEN_SECONDS)
                    audio = None

                if not text:
                    silent_count += 1
                    print(f"🔇 Тишина ({silent_count}/{SILENCE_LIMIT})")

                    if silent_count >= SILENCE_LIMIT:
                        print("💤 Нет активности — Jarvis засыпает")
                        jarvis_instance.sleep()
                        silent_count = 0
                        
                        if desktop_app:
                            desktop_app.update_status(False)
                        
                        break

                    continue

                print(f"🧠 Услышано: {text}")
                silent_count = 0
                
                # Добавляем в UI
                if desktop_app:
                    desktop_app.add_message('user', text)

                # ПРОВЕРКА ГОЛОСА
                if VOICE_VERIFICATION_ENABLED and audio is not None:
                    is_owner, similarity = verify_owner(audio)
                    
                    if not is_owner:
                        failed_verifications += 1
                        print(f"⚠️ Попытка {failed_verifications}/{MAX_FAILED_VERIFICATIONS}")
                        
                        if failed_verifications >= MAX_FAILED_VERIFICATIONS:
                            msg = "Слишком много неудачных попыток. Засыпаю."
                            print(f"🔒 {msg}")
                            
                            if desktop_app:
                                desktop_app.add_message('assistant', msg)
                            
                            if tts_instance:
                                tts_instance.say(msg)
                            
                            jarvis_instance.sleep()
                            
                            if desktop_app:
                                desktop_app.update_status(False)
                            
                            failed_verifications = 0
                            break
                        
                        msg = "Голос не распознан. Повторите."
                        
                        if desktop_app:
                            desktop_app.add_message('assistant', msg)
                        
                        if tts_instance:
                            tts_instance.say(msg)
                        continue
                    else:
                        failed_verifications = 0

                # Обрабатываем команду
                jarvis_instance.process_text(text)

                time.sleep(0.5)

    except Exception as e:
        print(f"⚠️ Ошибка в голосовом цикле: {e}")
        import traceback
        traceback.print_exc()


# ═══════════════════════════════════════
# ГЛАВНАЯ ФУНКЦИЯ
# ═══════════════════════════════════════

def main():
    global jarvis_instance, tts_instance, desktop_app
    
    print(f"\n{'='*60}")
    print(f"🤖 JARVIS AI ASSISTANT")
    print(f"📅 Запуск: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    # Задержка перед запуском
    print("⏳ Ожидание загрузки системы (5 секунд)...")
    time.sleep(5)
    
    # Проверка интернета
    wait_for_internet(timeout=15)
    
    # ═══════════════════════════════════════
    # ИНИЦИАЛИЗАЦИЯ
    # ═══════════════════════════════════════
    print("🤖 Jarvis загружается...")

    try:
        tts_instance = TTS()
        jarvis_instance = Jarvis(tts=tts_instance)
        stt = SpeechToText()
        
        # 🆕 СОЗДАЁМ DESKTOP APP (но не запускаем)
        print("🖥️ Инициализация desktop интерфейса...")
        desktop_app = JarvisDesktopApp(jarvis_instance)
        jarvis_instance.desktop_app = desktop_app
        print("✅ Desktop UI готов")
        
    except Exception as e:
        print(f"❌ Ошибка инициализации: {e}")
        import traceback
        traceback.print_exc()
        return

    print("🟢 Система готова")
    
    if VOICE_VERIFICATION_ENABLED:
        print("🔒 Проверка голоса: ВКЛЮЧЕНА")
    else:
        print("⚠️ Проверка голоса: ВЫКЛЮЧЕНА")
    
    print(f"💤 Jarvis ждёт обращения: «{JARVIS_NAME}»")
    
    # Уведомление о готовности
    startup_notification(tts_instance)

    # ═══════════════════════════════════════
    # 🆕 ЗАПУСК ГОЛОСОВОГО ЦИКЛА В ФОНЕ
    # ═══════════════════════════════════════
    
    voice_thread = threading.Thread(
        target=voice_loop,
        args=(jarvis_instance, stt, tts_instance, desktop_app),
        daemon=True
    )
    voice_thread.start()
    print("✅ Голосовой цикл запущен в фоне")
    
    # ═══════════════════════════════════════
    # 🆕 ЗАПУСК GUI В ГЛАВНОМ ПОТОКЕ
    # ═══════════════════════════════════════
    
    try:
        print("🖥️ Запуск GUI...")
        desktop_app.run()  # Блокирующий вызов
    except KeyboardInterrupt:
        print("\n🛑 Остановка вручную")
    except Exception as e:
        print(f"⚠️ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print(f"\n{'='*60}")
        print(f"🔴 Jarvis завершил работу")
        print(f"📅 Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    main()