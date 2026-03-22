# skills/music.py
import webbrowser
from pytube import Search


class MusicSkill:
    def __init__(self, tts=None):
        self.tts = tts
        self.keywords = ['включи музыку', 'включи песню', 'поставь музыку', 
                        'включи', 'поставь', 'запусти музыку']

    def can_handle(self, command: str) -> bool:
        command = command.lower()
        return any(keyword in command for keyword in self.keywords)

    def execute(self, command: str):
        # Извлекаем название песни
        query = self._extract_song(command)
        
        if not query:
            msg = "Какую музыку включить?"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return
        
        self.play_music(query)

    def _extract_song(self, command: str) -> str:
        """Извлекает название песни из команды"""
        for keyword in self.keywords:
            if keyword in command:
                song = command.split(keyword, 1)[-1].strip()
                return song
        return command

    def play_music(self, query: str):
        """Находит и включает музыку на YouTube"""
        try:
            msg = f"Ищу: {query}"
            print(f"🎵 {msg}")
            if self.tts:
                self.tts.say(f"Включаю {query}")
            
            # Поиск на YouTube
            search = Search(query)
            results = search.results
            
            if results:
                # Берём первый результат
                video = results[0]
                url = f"https://www.youtube.com/watch?v={video.video_id}"
                webbrowser.open(url)
                
                print(f"▶️ Включаю: {video.title}")
            else:
                msg = "Ничего не найдено"
                print(f"⚠️ {msg}")
                if self.tts:
                    self.tts.say(msg)
                    
        except Exception as e:
            print(f"❌ Ошибка воспроизведения: {e}")
            if self.tts:
                self.tts.say("Не удалось включить музыку")