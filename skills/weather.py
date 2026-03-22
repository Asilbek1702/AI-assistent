# weather.py
import requests
from config import WEATHER_API_KEY, WEATHER_CITY


class WeatherSkill:
    def __init__(self, tts=None):
        self.tts = tts
        self.api_key = WEATHER_API_KEY
        self.city = WEATHER_CITY
        self.keywords = ['погода', 'погоду', 'температура', 'какая погода']

    def can_handle(self, command: str) -> bool:
        command = command.lower()
        return any(keyword in command for keyword in self.keywords)

    def execute(self, command: str):
        weather = self.get_weather()
        if weather:
            msg = weather
            print(f"🌤️ {msg}")
            if self.tts:
                self.tts.say(msg)
        else:
            msg = "Не удалось получить данные о погоде"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)

    def get_weather(self):
        """Получает погоду через OpenWeatherMap API"""
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': self.city,
                'appid': self.api_key,
                'units': 'metric',
                'lang': 'ru'
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                
                temp = round(data['main']['temp'])
                feels_like = round(data['main']['feels_like'])
                description = data['weather'][0]['description']
                humidity = data['main']['humidity']
                
                return (f"Сейчас в городе {self.city} {temp} градусов, "
                       f"ощущается как {feels_like}. {description.capitalize()}. "
                       f"Влажность {humidity} процентов.")
            else:
                return None
        except Exception as e:
            print(f"❌ Ошибка получения погоды: {e}")
            return None