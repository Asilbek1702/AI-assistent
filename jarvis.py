# jarvis.py — исправлены только два места с баг-патчами.
# Остальной код оставлен без изменений.
#
# ИСПРАВЛЕНИЕ 1: wake_up() и sleep() — убран лишний первый аргумент 'active'
#   Было:   self.web_server.broadcast_status('active', True)  → TypeError
#   Стало:  self.web_server.broadcast_status(True)
#
# ИСПРАВЛЕНИЕ 2: reset() вызывал self.timer.stop_all() которого не существовало
#   Теперь TimerManager.stop_all() добавлен (см. core/timers.py)

import re
from core.timers import TimerManager
from core.memory_manager import MemoryManager
from core.llm_client import LLMClient
from core.brain import Brain
from ui.web_server import JarvisWebServer

from skills.smalltalk import SmallTalkSkill
from skills.system import SystemSkill
from skills.time import TimeSkill
from skills.weather import WeatherSkill
from skills.web_search import WebSearchSkill
from skills.music import MusicSkill
from skills.notes import NotesSkill
from skills.vision import VisionSkill
from skills.control import ControlSkill
from skills.telegram_skill import TelegramSkill
from skills.email_skill import EmailSkill


class Jarvis:
    def __init__(self, tts=None, web_server=None, desktop_app=None):
        self.active = False
        self.tts = tts
        self.web_server = web_server
        self.desktop_app = desktop_app

        self.timer  = TimerManager(tts=self.tts)
        self.memory = MemoryManager()
        self.llm    = LLMClient()
        self.brain  = Brain(self.llm, self.memory)

        self._init_skills()
        print("✅ Jarvis инициализирован")

    def _init_skills(self):
        self.smalltalk  = SmallTalkSkill(tts=self.tts)
        self.system     = SystemSkill(tts=self.tts)
        self.time_skill = TimeSkill(tts=self.tts)
        self.weather    = WeatherSkill(tts=self.tts)
        self.web_search = WebSearchSkill(tts=self.tts)
        self.music      = MusicSkill(tts=self.tts)
        self.notes      = NotesSkill(tts=self.tts)
        self.vision     = VisionSkill(tts=self.tts)
        self.control    = ControlSkill(tts=self.tts)
        self.telegram   = TelegramSkill(tts=self.tts)
        self.email      = EmailSkill(tts=self.tts)

    def wake_up(self):
        self.active = True
        print("🟢 Jarvis активен")
        if self.tts:
            self.tts.say("Я здесь, сэр")
        if self.web_server:
            # ИСПРАВЛЕНО: был broadcast_status('active', True) → TypeError
            self.web_server.broadcast_status(True)

    def sleep(self):
        self.active = False
        print("💤 Jarvis засыпает")
        if self.tts:
            self.tts.say("До встречи, сэр")
        if self.web_server:
            # ИСПРАВЛЕНО: был broadcast_status('active', False) → TypeError
            self.web_server.broadcast_status(False)

    def process_text(self, text: str):
        if not text or not text.strip():
            return

        decision = self.brain.decide(text, self.active)
        print(f"🧠 Решение: {decision} | Команда: {text}")

        if self.web_server:
            self.web_server.broadcast_message('user', text)

        if not self.active:
            if decision == "WAKE":
                self.wake_up()
            else:
                print("😴 Jarvis спит, игнорирую команду")
            return

        if decision == "SLEEP":
            self.sleep()
            return
        if decision == "IGNORE":
            print("🙈 Команда проигнорирована")
            return
        if decision == "COMMAND":
            self.handle_command(text)

    def handle_command(self, text: str):
        text_lower = text.lower()

        self.memory.remember(text)

        category = self.brain.classify_memory(text)
        if category:
            self.memory.remember_important(text, category)
            print(f"🧠 Сохранено в категорию: {category}")

        if self.control.can_handle(text):
            self.control.execute(text)
            return
        if self.vision.can_handle(text):
            self.vision.execute(text)
            return
        if self.telegram.can_handle(text):
            self.telegram.execute(text)
            return
        if self.email.can_handle(text):
            self.email.execute(text)
            return
        if self.music.can_handle(text):
            self.music.execute(text)
            return
        if self.web_search.can_handle(text):
            self.web_search.execute(text)
            return
        if self.notes.can_handle(text):
            self.notes.execute(text)
            return
        if self.weather.can_handle(text):
            self.weather.execute(text)
            return
        if self.time_skill.can_handle(text):
            self.time_skill.execute(text)
            return
        if self.system.can_handle(text):
            self.system.execute(text)
            return
        if self.smalltalk.can_handle(text):
            self.smalltalk.execute(text)
            return

        if any(kw in text_lower for kw in ["выключись", "стоп", "завершись"]):
            self.sleep()
            return

        if "последняя команда" in text_lower or "что я говорил" in text_lower:
            last = self.memory.get_last()
            msg = f"Последняя команда была: {last}" if last else "Команд ещё не было"
            self._respond(msg)
            return

        if "частые команды" in text_lower or "статистика" in text_lower:
            common = self.memory.get_most_used()
            msg = ("Самые частые команды: " + ", ".join(
                f"{cmd} ({count} раз)" for cmd, count in common
            )) if common else "Пока нет статистики команд"
            self._respond(msg)
            return

        if "очисти память" in text_lower or "забудь всё" in text_lower:
            self.memory.clear()
            self._respond("Память очищена")
            return

        if "очисти долгую память" in text_lower or "забудь важное" in text_lower:
            self.memory.clear_important()
            self._respond("Долгосрочная память очищена")
            return

        m = re.search(r'таймер (?:на )?(\d+)\s*(секунд[ыа]?|минут[ыа]?)', text_lower)
        if m:
            val, unit = int(m.group(1)), m.group(2)
            secs = val * 60 if "мин" in unit else val
            self.timer.start_timer(secs, "⏰ Таймер завершён!")
            self._respond(f"Таймер на {val} {unit} запущен")
            return

        m = re.search(r'напомни (?:через|о) (\d+)\s*(секунд[ыа]?|минут[ыа]?)\s*(.+)', text_lower)
        if m:
            val, unit, msg = int(m.group(1)), m.group(2), m.group(3).strip()
            secs = val * 60 if "мин" in unit else val
            self.timer.start_timer(secs, f"📌 Напоминание: {msg}")
            self._respond(f"Напомню через {val} {unit}")
            return

        if any(p in text_lower for p in ["что ты обо мне знаешь", "что знаешь", "моя информация"]):
            facts = self.memory.get_important()
            if not facts:
                self._respond("Я пока не сохранил важной информации о вас")
            else:
                for i, f in enumerate(facts, 1):
                    print(f"  {i}. [{f['type']}] {f['text']}")
                self._respond(f"Я знаю {len(facts)} важных фактов о вас. Подробности в консоли.")
            return

        self.handle_ai_chat(text)

    def handle_ai_chat(self, text: str):
        important = self.memory.get_important()
        context   = self.memory.get_context(limit=5)
        important_text = "\n".join(
            f"- [{f['type']}] {f['text']}" for f in important
        ) or "Нет сохранённых фактов"

        prompt = f"""Ты — голосовой ассистент Jarvis (Джарвис).
Ты вежливый, умный и немного саркастичный британский дворецкий.

ВАЖНАЯ ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ:
{important_text}

НЕДАВНИЙ КОНТЕКСТ РАЗГОВОРА:
{context}

ТЕКУЩИЙ ЗАПРОС ПОЛЬЗОВАТЕЛЯ:
{text}

Отвечай кратко (1-3 предложения), на русском языке."""

        answer = self.llm.ask(prompt)
        self._respond(answer if answer else "Извините, я не смог обработать ваш запрос")

    def _respond(self, message: str):
        if self.web_server:
            self.web_server.broadcast_message('assistant', message)
        if self.desktop_app:
            self.desktop_app.add_message('assistant', message)
        if self.tts:
            self.tts.say(message)

    def reset(self):
        self.active = False
        self.memory.clear()
        self.memory.clear_important()
        self.timer.stop_all()   # ИСПРАВЛЕНО: метод теперь существует в TimerManager
        print("🔄 Jarvis перезагружен")

    def get_status(self) -> dict:
        return {
            'active': self.active,
            'skills_count': 11,
            'memory_items': len(self.memory.get_context(limit=100)),
            'important_facts': len(self.memory.get_important()),
        }
