# skills/time.py
from datetime import datetime

# ИСПРАВЛЕНО: убрана строка "from ui.desktop_app import JarvisDesktopApp"
# Она создавала циклическую зависимость: skills → ui → jarvis → skills
# desktop_app передаётся снаружи как обычный объект — импортировать класс не нужно


class TimeSkill:
    def __init__(self, tts=None, desktop_app=None):
        self.tts = tts
        self.desktop_app = desktop_app

        self.keywords = {
            'time': ['время', 'сколько времени', 'который час'],
            'date': ['дата', 'какое число', 'какой день'],
            'day':  ['день недели'],
        }

        self.weekdays = {
            0: 'понедельник', 1: 'вторник',  2: 'среда',
            3: 'четверг',     4: 'пятница',  5: 'суббота', 6: 'воскресенье',
        }

        self.months = {
            1: 'января',   2: 'февраля',  3: 'марта',   4: 'апреля',
            5: 'мая',      6: 'июня',     7: 'июля',    8: 'августа',
            9: 'сентября', 10: 'октября', 11: 'ноября', 12: 'декабря',
        }

    def can_handle(self, command: str) -> bool:
        command = command.lower()
        return any(
            kw in command
            for kws in self.keywords.values()
            for kw in kws
        )

    def execute(self, command: str):
        command = command.lower()
        if any(w in command for w in self.keywords['time']):
            self.tell_time()
        elif any(w in command for w in self.keywords['date']):
            self.tell_date()
        elif any(w in command for w in self.keywords['day']):
            self.tell_weekday()

    def _respond(self, msg: str):
        print(f"🕐 {msg}")
        if self.desktop_app:
            self.desktop_app.add_message('assistant', msg)
        if self.tts:
            self.tts.say(msg)

    def tell_time(self):
        now = datetime.now()
        self._respond(f"Сейчас {now.hour} часов {now.minute:02d} минут")

    def tell_date(self):
        now = datetime.now()
        self._respond(f"Сегодня {now.day} {self.months[now.month]} {now.year} года")

    def tell_weekday(self):
        self._respond(f"Сегодня {self.weekdays[datetime.now().weekday()]}")
