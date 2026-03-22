# skills/time.py
from datetime import datetime
from ui.desktop_app import JarvisDesktopApp

class TimeSkill:
    def __init__(self, tts=None, desktop_app=None):
        self.tts = tts
        self.desktop_app = desktop_app
        
        self.keywords = {
            'time': ['время', 'сколько времени', 'который час'],
            'date': ['дата', 'какое число', 'какой день'],
            'day': ['день недели']
        }
        
        self.weekdays = {
            0: 'понедельник',
            1: 'вторник',
            2: 'среда',
            3: 'четверг',
            4: 'пятница',
            5: 'суббота',
            6: 'воскресенье'
        }
        
        self.months = {
            1: 'января', 2: 'февраля', 3: 'марта', 4: 'апреля',
            5: 'мая', 6: 'июня', 7: 'июля', 8: 'августа',
            9: 'сентября', 10: 'октября', 11: 'ноября', 12: 'декабря'
        }
    
    def can_handle(self, command: str) -> bool:
        """Проверяет, может ли навык обработать команду"""
        command = command.lower()
        
        for category in self.keywords.values():
            for keyword in category:
                if keyword in command:
                    return True
        return False
    
    def execute(self, command: str):
        """Выполняет команду, связанную со временем"""
        command = command.lower()
        
        # Текущее время
        if any(word in command for word in self.keywords['time']):
            self.tell_time()
        
        # Текущая дата
        elif any(word in command for word in self.keywords['date']):
            self.tell_date()
        
        # День недели
        elif any(word in command for word in self.keywords['day']):
            self.tell_weekday()
    
    def tell_time(self):
        """Сообщает текущее время"""
        now = datetime.now()
        hour = now.hour
        minute = now.minute
        
        msg = f"Сейчас {hour} часов {minute} минут"
        print(f"🕐 {msg}")

        if self.desktop_app:
            self.desktop_app.add_message('assistant', msg)

        if self.tts:
            self.tts.say(msg)
    
    def tell_date(self):
        """Сообщает текущую дату"""
        now = datetime.now()
        day = now.day
        month_name = self.months[now.month]
        year = now.year
        
        msg = f"Сегодня {day} {month_name} {year} года"
        print(f"📅 {msg}")

        if self.desktop_app:
            self.desktop_app.add_message('assistant', msg)

        if self.tts:
            self.tts.say(msg)
    
    def tell_weekday(self):
        """Сообщает день недели"""
        now = datetime.now()
        weekday = self.weekdays[now.weekday()]
        
        msg = f"Сегодня {weekday}"
        print(f"📆 {msg}")

        if self.desktop_app:
            self.desktop_app.add_message('assistant', msg)

        if self.tts:
            self.tts.say(msg)