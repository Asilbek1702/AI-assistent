# skills/system.py
import os
import subprocess
import platform
import psutil

class SystemSkill:
    def __init__(self, tts=None):
        self.tts = tts

        self.keywords = {
            'open_app': ['открой', 'запусти', 'включи'],
            'close_app': ['закрой', 'выключи', 'останови'],
        }

    def can_handle(self, command: str) -> bool:
        """Проверяет, может ли навык обработать команду"""
        command = command.lower()
        return any(
            keyword in command
            for category in self.keywords.values()
            for keyword in category
        )

    def execute(self, command: str):
        """Выполняет системную команду"""
        command = command.lower()

        if self._has('open_app', command):
            self.open_application(command)
            return
        
        if self._has('close_app', command):
            self.close_application(command)
            return

    def _has(self, category, command):
        """Проверяет наличие ключевого слова"""
        return any(word in command for word in self.keywords[category])

    def open_application(self, command: str):
        """Открывает приложение"""
        apps = {
            'браузер': self._open_browser,
            'chrome': self._open_browser,
            'блокнот': self._open_notepad,
            'калькулятор': self._open_calculator
        }

        for name, func in apps.items():
            if name in command:
                print(f"📂 Открываю {name}")
                if self.tts:
                    self.tts.say(f"Открываю {name}")
                func()
                return

        msg = "Не могу найти это приложение"
        print(f"⚠️ {msg}")
        if self.tts:
            self.tts.say(msg)

    def close_application(self, command: str):
        """Закрывает приложение"""
        apps = {
            'браузер': ['chrome.exe', 'firefox.exe', 'msedge.exe'],
            'chrome': ['chrome.exe'],
            'блокнот': ['notepad.exe'],
            'калькулятор': ['calculator.exe', 'calc.exe']
        }

        for name, processes in apps.items():
            if name in command:
                print(f"📂 Закрываю {name}")
                if self.tts:
                    self.tts.say(f"Закрываю {name}")
                
                self._kill_processes(processes)
                return

        msg = "Не могу найти это приложение"
        print(f"⚠️ {msg}")
        if self.tts:
            self.tts.say(msg)

    def _kill_processes(self, process_names):
        """Закрывает процессы по именам"""
        killed = False
        
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'].lower() in [p.lower() for p in process_names]:
                    proc.terminate()  # Мягкое завершение
                    killed = True
                    print(f"  ✅ Закрыт: {proc.info['name']}")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        if not killed:
            print("  ⚠️ Процесс не найден")

    def _open_browser(self):
        """Открывает браузер"""
        try:
            system = platform.system()
            if system == "Windows":
                os.startfile("chrome.exe")
            elif system == "Darwin":
                subprocess.call(["open", "-a", "Google Chrome"])
            else:
                subprocess.call(["google-chrome"])
        except Exception as e:
            print(f"❌ Не удалось открыть браузер: {e}")
            if self.tts:
                self.tts.say("Не удалось открыть браузер")

    def _open_notepad(self):
        """Открывает блокнот"""
        try:
            if platform.system() == "Windows":
                os.startfile("notepad.exe")
            else:
                subprocess.call(["gedit"])
        except Exception as e:
            print(f"❌ Не удалось открыть блокнот: {e}")
            if self.tts:
                self.tts.say("Не удалось открыть блокнот")

    def _open_calculator(self):
        """Открывает калькулятор"""
        try:
            if platform.system() == "Windows":
                os.startfile("calc.exe")
            else:
                subprocess.call(["gnome-calculator"])
        except Exception as e:
            print(f"❌ Не удалось открыть калькулятор: {e}")
            if self.tts:
                self.tts.say("Не удалось открыть калькулятор")