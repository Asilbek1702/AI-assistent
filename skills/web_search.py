# web_search.py
import webbrowser
import requests
from bs4 import BeautifulSoup
import wikipedia


class WebSearchSkill:
    def __init__(self, tts=None):
        self.tts = tts
        wikipedia.set_lang("ru")
        
        self.keywords = {
            'google': ['найди в интернете', 'поищи в гугле', 'загугли'],
            'youtube': ['найди на ютубе', 'поищи видео', 'найди видео'],
            'wikipedia': ['википедия', 'что такое', 'кто такой']
        }

    def can_handle(self, command: str) -> bool:
        command = command.lower()
        for category in self.keywords.values():
            if any(keyword in command for keyword in category):
                return True
        return False

    def execute(self, command: str):
        command = command.lower()
        
        # Google поиск
        if any(word in command for word in self.keywords['google']):
            query = self._extract_query(command, self.keywords['google'])
            self.google_search(query)
        
        # YouTube поиск
        elif any(word in command for word in self.keywords['youtube']):
            query = self._extract_query(command, self.keywords['youtube'])
            self.youtube_search(query)
        
        # Wikipedia
        elif any(word in command for word in self.keywords['wikipedia']):
            query = self._extract_query(command, self.keywords['wikipedia'])
            self.wikipedia_search(query)

    def _extract_query(self, command: str, keywords: list) -> str:
        """Извлекает поисковый запрос из команды"""
        for keyword in keywords:
            if keyword in command:
                query = command.split(keyword, 1)[-1].strip()
                return query
        return command

    def google_search(self, query: str):
        """Открывает Google поиск"""
        if not query:
            msg = "Что искать?"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return
        
        url = f"https://www.google.com/search?q={query}"
        webbrowser.open(url)
        
        msg = f"Ищу в Google: {query}"
        print(f"🔍 {msg}")
        if self.tts:
            self.tts.say(f"Ищу {query}")

    def youtube_search(self, query: str):
        """Открывает YouTube поиск"""
        if not query:
            msg = "Какое видео найти?"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return
        
        url = f"https://www.youtube.com/results?search_query={query}"
        webbrowser.open(url)
        
        msg = f"Ищу на YouTube: {query}"
        print(f"🎥 {msg}")
        if self.tts:
            self.tts.say(f"Ищу видео {query}")

    def wikipedia_search(self, query: str):
        """Ищет в Википедии и читает краткое описание"""
        if not query:
            msg = "Что найти в Википедии?"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return
        
        try:
            # Получаем краткое описание
            summary = wikipedia.summary(query, sentences=2)
            
            print(f"📖 Википедия: {summary}")
            if self.tts:
                self.tts.say(summary)
        except wikipedia.exceptions.DisambiguationError as e:
            msg = f"Найдено несколько значений. Уточните запрос."
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
        except wikipedia.exceptions.PageError:
            msg = f"Статья не найдена в Википедии"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
        except Exception as e:
            print(f"❌ Ошибка Wikipedia: {e}")