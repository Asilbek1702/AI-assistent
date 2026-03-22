# skills/vision.py
import sys
from PIL import Image
import pytesseract
import mss
from datetime import datetime

# Import pyautogui only for Python 3.11; otherwise fall back to mss for screenshots
try:
    if sys.version_info[:2] == (3, 11):
        import pyautogui
    else:
        pyautogui = None
except Exception:
    pyautogui = None
try:
    import cv2
except ModuleNotFoundError:
    cv2 = None
    import sys
    if sys.version_info >= (3, 14):
        print("⚠️ Optional dependency 'cv2' not found for this Python version.\n" \
              "Run the project using the Python 3.11 venv we created (.venv311).\n" \
              "Activate it with: .\\.venv311\\Scripts\\Activate.ps1 (PowerShell) or .\\.venv311\\Scripts\\activate (cmd).\n" \
              "Then run your script again.\n")
    else:
        print("⚠️ Optional dependency 'cv2' not found. Install it with: python -m pip install opencv-python")
import numpy as np


class VisionSkill:
    def __init__(self, tts=None):
        self.tts = tts
        
        # Путь к Tesseract (укажи свой путь на Windows)
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        self.keywords = {
            'read_screen': ['прочитай экран', 'что на экране', 'прочитай текст'],
            'screenshot': ['сделай скриншот', 'скриншот'],
            'find_on_screen': ['найди на экране', 'где находится']
        }

    def can_handle(self, command: str) -> bool:
        command = command.lower()
        for category in self.keywords.values():
            if any(keyword in command for keyword in category):
                return True
        return False

    def execute(self, command: str):
        command = command.lower()
        
        # Прочитать текст с экрана
        if any(word in command for word in self.keywords['read_screen']):
            self.read_screen()
        
        # Скриншот
        elif any(word in command for word in self.keywords['screenshot']):
            self.take_screenshot()
        
        # Найти на экране
        elif any(word in command for word in self.keywords['find_on_screen']):
            query = self._extract_query(command, self.keywords['find_on_screen'])
            self.find_on_screen(query)

    def _extract_query(self, command: str, keywords: list) -> str:
        for keyword in keywords:
            if keyword in command:
                return command.split(keyword, 1)[-1].strip()
        return ""

    def read_screen(self):
        """Читает текст с экрана через OCR"""
        try:
            msg = "Читаю экран"
            print(f"👁️ {msg}")
            if self.tts:
                self.tts.say(msg)
            
            # Делаем скриншот
            with mss.mss() as sct:
                monitor = sct.monitors[1]  # Главный монитор
                screenshot = sct.grab(monitor)
                
                # Конвертируем в PIL Image
                img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
                
                # OCR
                text = pytesseract.image_to_string(img, lang='rus+eng')
                
                if text.strip():
                    print(f"📖 Текст на экране:\n{text}")
                    
                    # Читаем первые 100 символов
                    short_text = text[:100]
                    if self.tts:
                        self.tts.say(short_text)
                else:
                    msg = "Текст на экране не найден"
                    print(f"⚠️ {msg}")
                    if self.tts:
                        self.tts.say(msg)
                        
        except Exception as e:
            print(f"❌ Ошибка OCR: {e}")
            if self.tts:
                self.tts.say("Не удалось прочитать экран")

    def take_screenshot(self):
        """Делает скриншот"""
        try:
            filename = f"data/screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            if pyautogui:
                screenshot = pyautogui.screenshot()
                screenshot.save(filename)
            else:
                # Fallback to mss if pyautogui is not available
                with mss.mss() as sct:
                    monitor = sct.monitors[1]
                    sct_img = sct.grab(monitor)
                    img = Image.frombytes('RGB', sct_img.size, sct_img.rgb)
                    img.save(filename)
            
            msg = f"Скриншот сохранён"
            print(f"📸 {msg}: {filename}")
            if self.tts:
                self.tts.say(msg)
                
        except Exception as e:
            print(f"❌ Ошибка скриншота: {e}")

    def find_on_screen(self, query: str):
        """Ищет элемент на экране (пример с распознаванием объектов)"""
        msg = f"Ищу на экране: {query}"
        print(f"🔍 {msg}")
        if self.tts:
            self.tts.say(f"Ищу {query}")
        
        # Здесь можно добавить YOLO или другую CV модель
        # Пока просто говорим что ищем