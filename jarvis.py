"""
Jarvis - Голосовой ассистент
Версия: 2.0
Автор: Your Name
"""

import re
from core.timers import TimerManager
from core.memory_manager import MemoryManager
from core.llm_client import LLMClient
from core.brain import Brain
from ui.web_server import JarvisWebServer

# Базовые навыки
from skills.smalltalk import SmallTalkSkill
from skills.system import SystemSkill
from skills.time import TimeSkill

# Расширенные навыки
from skills.weather import WeatherSkill
from skills.web_search import WebSearchSkill
from skills.music import MusicSkill
from skills.notes import NotesSkill
from skills.vision import VisionSkill
from skills.control import ControlSkill
from skills.telegram_skill import TelegramSkill
from skills.email_skill import EmailSkill


class Jarvis:
    """
    Главный класс голосового ассистента Jarvis
    
    Attributes:
        active (bool): Статус активности ассистента
        tts: Система синтеза речи
        timer (TimerManager): Менеджер таймеров и напоминаний
        memory (MemoryManager): Менеджер памяти и контекста
        llm (LLMClient): Клиент для работы с LLM
        brain (Brain): Мозг ассистента для принятия решений
    """
    
    def __init__(self, tts=None, web_server=None, desktop_app=None):
        """
        Инициализация ассистента
        
        Args:
            tts: Объект синтеза речи (опционально)
            web_server: Веб-сервер для интерфейса (опционально)
            desktop_app: Desktop приложение (опционально)
        """
        self.active = False
        self.tts = tts
        self.web_server = web_server
        self.desktop_app = desktop_app
        
        # Инициализация компонентов
        self.timer = TimerManager(tts=self.tts)
        self.memory = MemoryManager()
        self.llm = LLMClient()
        self.brain = Brain(self.llm, self.memory)
        
        # Инициализация всех навыков
        self._init_skills()
        
        print("✅ Jarvis инициализирован")

    def _init_skills(self):
        """Инициализация всех навыков ассистента"""
        # Базовые навыки
        self.smalltalk = SmallTalkSkill(tts=self.tts)
        self.system = SystemSkill(tts=self.tts)
        self.time_skill = TimeSkill(tts=self.tts)
        
        # Расширенные навыки
        self.weather = WeatherSkill(tts=self.tts)
        self.web_search = WebSearchSkill(tts=self.tts)
        self.music = MusicSkill(tts=self.tts)
        self.notes = NotesSkill(tts=self.tts)
        self.vision = VisionSkill(tts=self.tts)
        self.control = ControlSkill(tts=self.tts)
        self.telegram = TelegramSkill(tts=self.tts)
        self.email = EmailSkill(tts=self.tts)

    def wake_up(self):
        """Активация ассистента"""
        self.active = True
        print("🟢 Jarvis активен")
        if self.tts:
            self.tts.say("Я здесь, сэр")
        
        # Уведомить веб-интерфейс
        if self.web_server:
            self.web_server.broadcast_status('active', True)

    def sleep(self):
        """Деактивация ассистента"""
        self.active = False
        print("💤 Jarvis засыпает")
        if self.tts:
            self.tts.say("До встречи, сэр")
        
        # Уведомить веб-интерфейс
        if self.web_server:
            self.web_server.broadcast_status('active', False)

    def process_text(self, text: str):
        """
        Обработка текстового ввода
        
        Args:
            text (str): Текст команды от пользователя
        """
        if not text or not text.strip():
            return
        
        # Принятие решения мозгом
        decision = self.brain.decide(text, self.active)
        print(f"🧠 Решение: {decision} | Команда: {text}")

        # Отправка в веб-интерфейс
        if self.web_server:
            self.web_server.broadcast_message('user', text)

        # Обработка в зависимости от статуса
        if not self.active:
            if decision == "WAKE":
                self.wake_up()
            else:
                print("😴 Jarvis спит, игнорирую команду")
            return

        # Обработка команд в активном режиме
        if decision == "SLEEP":
            self.sleep()
            return

        if decision == "IGNORE":
            print("🙈 Команда проигнорирована")
            return

        if decision == "COMMAND":
            self.handle_command(text)
            return

    def handle_command(self, text: str):
        """
        Обработка команды пользователя
        
        Args:
            text (str): Текст команды
        """
        text_lower = text.lower()

        # Сохранение команды в память
        self.memory.remember(text)

        # Классификация и сохранение важной информации
        category = self.brain.classify_memory(text)
        if category:
            self.memory.remember_important(text, category)
            print(f"🧠 Сохранено в категорию: {category}")

        # ═══════════════════════════════════════
        # ПРОВЕРКА НАВЫКОВ (по приоритету)
        # ═══════════════════════════════════════

        # 1️⃣ Управление компьютером (высший приоритет)
        if self.control.can_handle(text):
            self.control.execute(text)
            return

        # 2️⃣ Computer Vision (работа с изображениями)
        if self.vision.can_handle(text):
            self.vision.execute(text)
            return
        
        # 3️⃣ Telegram (отправка сообщений)
        if self.telegram.can_handle(text):
            self.telegram.execute(text)
            return
        
        # 4️⃣ Email (работа с почтой)
        if self.email.can_handle(text):
            self.email.execute(text)
            return

        # 5️⃣ Музыка (воспроизведение)
        if self.music.can_handle(text):
            self.music.execute(text)
            return

        # 6️⃣ Веб-поиск
        if self.web_search.can_handle(text):
            self.web_search.execute(text)
            return

        # 7️⃣ Заметки
        if self.notes.can_handle(text):
            self.notes.execute(text)
            return

        # 8️⃣ Погода
        if self.weather.can_handle(text):
            self.weather.execute(text)
            return

        # 9️⃣ Время и дата
        if self.time_skill.can_handle(text):
            self.time_skill.execute(text)
            return

        # 🔟 Системные команды
        if self.system.can_handle(text):
            self.system.execute(text)
            return

        # 1️⃣1️⃣ SmallTalk (общение)
        if self.smalltalk.can_handle(text):
            self.smalltalk.execute(text)
            return
    
        # ═══════════════════════════════════════
        # ВСТРОЕННЫЕ КОМАНДЫ
        # ═══════════════════════════════════════

        # Команда выключения
        if any(keyword in text_lower for keyword in ["выключись", "стоп", "завершись"]):
            self.sleep()
            return

        # Последняя команда
        if "последняя команда" in text_lower or "что я говорил" in text_lower:
            last = self.memory.get_last()
            msg = f"Последняя команда была: {last}" if last else "Команд ещё не было"
            print(f"📝 {msg}")
            self._respond(msg)
            return

        # Статистика команд
        if "частые команды" in text_lower or "статистика" in text_lower:
            common = self.memory.get_most_used()
            if not common:
                msg = "Пока нет статистики команд"
            else:
                msg = "Самые частые команды: " + ", ".join(
                    f"{cmd} ({count} раз)" for cmd, count in common
                )
            print(f"📊 {msg}")
            self._respond(msg)
            return
        
        # Очистка памяти
        if "очисти память" in text_lower or "забудь всё" in text_lower:
            self.memory.clear()
            msg = "Память очищена"
            print(f"🧹 {msg}")
            self._respond(msg)
            return

        # Очистка долгой памяти
        if "очисти долгую память" in text_lower or "забудь важное" in text_lower:
            self.memory.clear_important()
            msg = "Долгосрочная память очищена"
            print(f"🧹 {msg}")
            self._respond(msg)
            return

        # Таймер
        timer_match = re.search(r'таймер (?:на )?(\d+)\s*(секунд[ыа]?|минут[ыа]?)', text_lower)
        if timer_match:
            value = int(timer_match.group(1))
            unit = timer_match.group(2)
            seconds = value * 60 if "мин" in unit else value
            self.timer.start_timer(seconds, "⏰ Таймер завершён!")
            msg = f"Таймер на {value} {unit} запущен"
            print(f"⏱️ {msg}")
            self._respond(msg)
            return

        # Напоминание
        reminder_match = re.search(r'напомни (?:через|о) (\d+)\s*(секунд[ыа]?|минут[ыа]?)\s*(.+)', text_lower)
        if reminder_match:
            value = int(reminder_match.group(1))
            unit = reminder_match.group(2)
            message = reminder_match.group(3).strip()
            seconds = value * 60 if "мин" in unit else value
            self.timer.start_timer(seconds, f"📌 Напоминание: {message}")
            msg = f"Напомню через {value} {unit}"
            print(f"📌 {msg}")
            self._respond(msg)
            return

        # Что ты знаешь обо мне
        if any(phrase in text_lower for phrase in ["что ты обо мне знаешь", "что знаешь", "моя информация"]):
            facts = self.memory.get_important()
            if not facts:
                msg = "Я пока не сохранил важной информации о вас"
                print(f"🧠 {msg}")
                self._respond(msg)
            else:
                print("🧠 Важные факты о вас:")
                for i, f in enumerate(facts, 1):
                    print(f"  {i}. [{f['type']}] {f['text']}")
                msg = f"Я знаю {len(facts)} важных фактов о вас. Подробности в консоли."
                self._respond(msg)
            return

        # ═══════════════════════════════════════
        # AI ЧАТ (последний вариант)
        # ═══════════════════════════════════════
        self.handle_ai_chat(text)

    def handle_ai_chat(self, text: str):
        """
        Обработка через AI-чат
        
        Args:
            text (str): Текст запроса пользователя
        """
        # Получение контекста из памяти
        important = self.memory.get_important()
        context = self.memory.get_context(limit=5)

        # Формирование текста важных фактов
        important_text = "\n".join(
            f"- [{f['type']}] {f['text']}" for f in important
        ) if important else "Нет сохранённых фактов"

        # Создание промпта
        prompt = f"""
Ты — голосовой ассистент Jarvis (Джарвис).
Ты вежливый, умный и немного саркастичный британский дворецкий.
Ты помнишь пользователя и учитываешь прошлый контекст разговора.

ВАЖНАЯ ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ:
{important_text}

НЕДАВНИЙ КОНТЕКСТ РАЗГОВОРА:
{context}

ТЕКУЩИЙ ЗАПРОС ПОЛЬЗОВАТЕЛЯ:
{text}

ИНСТРУКЦИИ:
- Отвечай кратко и по существу (1-3 предложения)
- Используй информацию о пользователе для персонализации
- Будь полезным и дружелюбным
- Не повторяй вопрос пользователя в ответе
- Отвечай на русском языке

Твой ответ:
"""
        
        # Получение ответа от LLM
        answer = self.llm.ask(prompt)

        if answer:
            print(f"🤖 Jarvis: {answer}")
            self._respond(answer)
        else:
            error_msg = "Извините, я не смог обработать ваш запрос"
            print(f"⚠️ {error_msg}")
            self._respond(error_msg)

    def _respond(self, message: str):
        """
        Универсальный метод для отправки ответа
        
        Args:
            message (str): Текст ответа
        """
        # Отправка в веб-интерфейс
        if self.web_server:
            self.web_server.broadcast_message('assistant', message)

        # Отправка в desktop UI
        if self.desktop_app:
            self.desktop_app.add_message('assistant', message)

        # Озвучивание через TTS
        if self.tts:
            self.tts.say(message)

    def get_status(self) -> dict:
        """
        Получение статуса ассистента
        
        Returns:
            dict: Словарь с информацией о статусе
        """
        return {
            'active': self.active,
            'skills_count': 11,
            'memory_items': len(self.memory.get_context(limit=100)),
            'important_facts': len(self.memory.get_important())
        }

    def reset(self):
        """Полный сброс ассистента"""
        self.active = False
        self.memory.clear()
        self.memory.clear_important()
        self.timer.stop_all()
        print("🔄 Jarvis перезагружен")


# ═══════════════════════════════════════
# ТОЧКА ВХОДА
# ═══════════════════════════════════════

if __name__ == "__main__":
    print("=" * 50)
    print("JARVIS - Voice Assistant")
    print("=" * 50)
    
    # Инициализация без TTS для тестирования
    jarvis = Jarvis(tts=None)
    
    # Тестовые команды
    test_commands = [
        "Jarvis",
        "привет",
        "какая сегодня погода",
        "поставь таймер на 5 секунд",
        "что ты обо мне знаешь",
        "выключись"
    ]
    
    print("\n🧪 Запуск тестовых команд:\n")
    for cmd in test_commands:
        print(f">>> {cmd}")
        jarvis.process_text(cmd)
        print()
    
    print("✅ Тестирование завершено")