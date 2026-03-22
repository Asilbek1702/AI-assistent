"""
Навык управления компьютером
Исправлена работа с процессами
"""

import os
import subprocess
import psutil
import time

class ControlSkill:
    def __init__(self, tts=None):
        self.tts = tts
        
        # 🆕 Словарь для отслеживания запущенных процессов
        self.running_processes = {}
        
        # Карта приложений (название -> исполняемый файл)
        self.app_map = {
            'калькулятор': 'calc.exe',
            'блокнот': 'notepad.exe',
            'проводник': 'explorer.exe',
            'браузер': 'chrome.exe',
            'chrome': 'chrome.exe',
            'firefox': 'firefox.exe',
            'paint': 'mspaint.exe',
            'пейнт': 'mspaint.exe',
            'word': 'WINWORD.EXE',
            'ворд': 'WINWORD.EXE',
            'excel': 'EXCEL.EXE',
            'эксель': 'EXCEL.EXE',
            'telegram': 'Telegram.exe',
            'телеграм': 'Telegram.exe',
            'discord': 'Discord.exe',
            'дискорд': 'Discord.exe',
            'spotify': 'Spotify.exe',
            'спотифай': 'Spotify.exe',
        }

    def can_handle(self, text: str) -> bool:
        """Проверка, может ли навык обработать команду"""
        text_lower = text.lower()
        
        # Команды открытия/закрытия
        open_keywords = ['открой', 'запусти', 'включи', 'открыть']
        close_keywords = ['закрой', 'останови', 'выключи', 'закрыть']
        
        # Управление громкостью
        volume_keywords = ['громкость', 'звук', 'тише', 'громче']
        
        # Управление системой
        system_keywords = ['перезагрузка', 'выключение', 'сон', 'блокировка']
        
        return (
            any(kw in text_lower for kw in open_keywords) or
            any(kw in text_lower for kw in close_keywords) or
            any(kw in text_lower for kw in volume_keywords) or
            any(kw in text_lower for kw in system_keywords)
        )

    def execute(self, text: str):
        """Выполнение команды управления"""
        text_lower = text.lower()
        
        # 1. Открытие приложения
        if any(kw in text_lower for kw in ['открой', 'запусти', 'включи']):
            self._open_application(text_lower)
            return
        
        # 2. Закрытие приложения
        if any(kw in text_lower for kw in ['закрой', 'останови', 'выключи']):
            self._close_application(text_lower)
            return
        
        # 3. Управление громкостью
        if 'громче' in text_lower:
            self._change_volume(increase=True)
            return
        
        if 'тише' in text_lower:
            self._change_volume(increase=False)
            return
        
        # 4. Системные команды
        if 'перезагрузка' in text_lower:
            self._system_command('перезагрузка')
            return
        
        if 'выключение' in text_lower:
            self._system_command('выключение')
            return
        
        if 'блокировка' in text_lower or 'заблокируй' in text_lower:
            self._system_command('блокировка')
            return

    def _open_application(self, text: str):
        """Открытие приложения"""
        # Ищем название приложения в команде
        app_name = None
        exe_name = None
        
        for name, exe in self.app_map.items():
            if name in text:
                app_name = name
                exe_name = exe
                break
        
        if not app_name:
            msg = "Не могу определить, что открыть"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return
        
        try:
            print(f"📂 Открываю {app_name}...")
            
            # 🆕 Запускаем процесс и сохраняем его PID
            if exe_name == 'calc.exe':
                process = subprocess.Popen(['calc'])
            elif exe_name == 'notepad.exe':
                process = subprocess.Popen(['notepad'])
            elif exe_name == 'mspaint.exe':
                process = subprocess.Popen(['mspaint'])
            elif exe_name == 'explorer.exe':
                process = subprocess.Popen(['explorer'])
            elif exe_name == 'chrome.exe':
                process = subprocess.Popen(['start', 'chrome'], shell=True)
            elif exe_name == 'firefox.exe':
                process = subprocess.Popen(['start', 'firefox'], shell=True)
            else:
                # Для других приложений
                process = subprocess.Popen([exe_name])
            
            # 🆕 Сохраняем PID процесса
            time.sleep(0.5)  # Даём время на запуск
            
            # Ищем процесс по имени
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'].lower() == exe_name.lower():
                        self.running_processes[app_name] = proc.info['pid']
                        print(f"  ✅ PID сохранён: {proc.info['pid']}")
                        break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            msg = f"{app_name.capitalize()} открыт"
            print(f"✅ {msg}")
            if self.tts:
                self.tts.say(msg)
                
        except FileNotFoundError:
            msg = f"Не могу найти {app_name}"
            print(f"❌ {msg}")
            if self.tts:
                self.tts.say(msg)
        except Exception as e:
            msg = f"Ошибка при открытии {app_name}"
            print(f"❌ {msg}: {e}")
            if self.tts:
                self.tts.say(msg)

    def _close_application(self, text: str):
        """Закрытие приложения"""
        # Ищем название приложения
        app_name = None
        exe_name = None
        
        for name, exe in self.app_map.items():
            if name in text:
                app_name = name
                exe_name = exe
                break
        
        if not app_name:
            msg = "Не могу определить, что закрыть"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return
        
        try:
            print(f"📂 Закрываю {app_name}...")
            
            closed = False
            
            # 🆕 Способ 1: Пробуем закрыть по сохранённому PID
            if app_name in self.running_processes:
                pid = self.running_processes[app_name]
                try:
                    proc = psutil.Process(pid)
                    proc.terminate()
                    proc.wait(timeout=3)
                    closed = True
                    print(f"  ✅ Закрыт по PID: {pid}")
                    del self.running_processes[app_name]
                except (psutil.NoSuchProcess, psutil.TimeoutExpired):
                    print(f"  ⚠️ Процесс PID {pid} не найден")
            
            # 🆕 Способ 2: Ищем все процессы с таким именем
            if not closed:
                killed_count = 0
                for proc in psutil.process_iter(['pid', 'name']):
                    try:
                        if proc.info['name'].lower() == exe_name.lower():
                            proc.terminate()
                            proc.wait(timeout=3)
                            killed_count += 1
                            print(f"  ✅ Закрыт процесс: {proc.info['pid']}")
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                        continue
                
                if killed_count > 0:
                    closed = True
            
            # 🆕 Способ 3: Используем taskkill (последний вариант)
            if not closed:
                result = subprocess.run(
                    ['taskkill', '/F', '/IM', exe_name],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    closed = True
                    print(f"  ✅ Закрыт через taskkill")
            
            if closed:
                msg = f"{app_name.capitalize()} закрыт"
                print(f"✅ {msg}")
                if self.tts:
                    self.tts.say(msg)
            else:
                msg = f"{app_name.capitalize()} не найден или уже закрыт"
                print(f"⚠️ {msg}")
                if self.tts:
                    self.tts.say(msg)
                    
        except Exception as e:
            msg = f"Ошибка при закрытии {app_name}"
            print(f"❌ {msg}: {e}")
            if self.tts:
                self.tts.say(msg)

    def _change_volume(self, increase: bool):
        """Изменение громкости"""
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            
            current = volume.GetMasterVolumeLevelScalar()
            new_volume = min(1.0, current + 0.1) if increase else max(0.0, current - 0.1)
            volume.SetMasterVolumeLevelScalar(new_volume, None)
            
            msg = f"Громкость {'увеличена' if increase else 'уменьшена'}"
            print(f"🔊 {msg}")
            if self.tts:
                self.tts.say(msg)
                
        except ImportError:
            msg = "Установите библиотеку pycaw: pip install pycaw"
            print(f"❌ {msg}")
            if self.tts:
                self.tts.say("Не могу изменить громкость")
        except Exception as e:
            print(f"❌ Ошибка изменения громкости: {e}")

    def _system_command(self, command: str):
        """Выполнение системной команды"""
        try:
            if command == 'блокировка':
                os.system('rundll32.exe user32.dll,LockWorkStation')
                msg = "Блокирую систему"
            elif command == 'перезагрузка':
                msg = "Перезагружаю систему"
                if self.tts:
                    self.tts.say(msg)
                os.system('shutdown /r /t 5')
            elif command == 'выключение':
                msg = "Выключаю систему"
                if self.tts:
                    self.tts.say(msg)
                os.system('shutdown /s /t 5')
            else:
                return
            
            print(f"⚡ {msg}")
            if self.tts and command == 'блокировка':
                self.tts.say(msg)
                
        except Exception as e:
            print(f"❌ Ошибка выполнения системной команды: {e}")