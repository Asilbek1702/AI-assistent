"""
Text-to-Speech модуль
Исправлен выбор мужского голоса
"""

import pyttsx3
import threading

class TTS:
    def __init__(self):
        """Инициализация TTS с мужским голосом"""
        self.engine = pyttsx3.init()
        self.lock = threading.Lock()
        
        # Получаем все доступные голоса
        voices = self.engine.getProperty('voices')
        
        print("🔍 Доступные голоса:")
        for i, voice in enumerate(voices):
            print(f"  {i}. {voice.name} ({voice.id})")
            print(f"     Languages: {voice.languages}")
            print(f"     Gender: {voice.gender if hasattr(voice, 'gender') else 'Unknown'}")
        
        # 🆕 ПРИОРИТЕТ МУЖСКИХ ГОЛОСОВ
        male_voice = None
        
        # 1. Ищем русский мужской голос
        for voice in voices:
            name_lower = voice.name.lower()
            
            # Список мужских голосов Windows
            male_keywords = [
                'pavel',      # Microsoft Pavel (мужской русский)
                'yuriy',      # Yuri (мужской русский)
                'male',       # Явное указание
                'maxim',      # Maxim (мужской русский)
                'david',      # David (английский мужской)
                'mark',       # Mark (английский мужской)
                'george',     # George (английский мужской)
            ]
            
            # Исключаем женские голоса
            female_keywords = ['irina', 'zira', 'female', 'elena', 'anna', 'hazel']
            
            is_male = any(kw in name_lower for kw in male_keywords)
            is_female = any(kw in name_lower for kw in female_keywords)
            
            if is_male and not is_female:
                # Проверяем русский язык
                if any('ru' in str(lang).lower() for lang in voice.languages):
                    male_voice = voice
                    print(f"✅ Найден мужской русский голос: {voice.name}")
                    break
        
        # 2. Если русского мужского нет, берём английский мужской
        if not male_voice:
            for voice in voices:
                name_lower = voice.name.lower()
                male_keywords = ['david', 'mark', 'george', 'male']
                female_keywords = ['irina', 'zira', 'female', 'elena', 'anna', 'hazel']
                
                is_male = any(kw in name_lower for kw in male_keywords)
                is_female = any(kw in name_lower for kw in female_keywords)
                
                if is_male and not is_female:
                    male_voice = voice
                    print(f"⚠️ Русский мужской голос не найден")
                    print(f"✅ Используется английский мужской: {voice.name}")
                    break
        
        # 3. Если вообще нет мужских - берём первый русский
        if not male_voice:
            for voice in voices:
                if any('ru' in str(lang).lower() for lang in voice.languages):
                    male_voice = voice
                    print(f"⚠️ Мужской голос не найден")
                    print(f"✅ Используется первый русский: {voice.name}")
                    break
        
        # 4. В крайнем случае - первый доступный
        if not male_voice and voices:
            male_voice = voices[0]
            print(f"⚠️ Ни одного подходящего голоса не найдено")
            print(f"✅ Используется по умолчанию: {male_voice.name}")
        
        # Устанавливаем выбранный голос
        if male_voice:
            self.engine.setProperty('voice', male_voice.id)
            print(f"🗣️ Установлен голос: {male_voice.name}")
        else:
            print("❌ Не удалось установить голос!")
        
        # Настройки речи
        self.engine.setProperty('rate', 150)    # Скорость (слов в минуту)
        self.engine.setProperty('volume', 1.0)  # Громкость (0.0 - 1.0)

    def say(self, text: str):
        """
        Произнести текст
        
        Args:
            text (str): Текст для произношения
        """
        if not text:
            return
        
        with self.lock:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"❌ Ошибка TTS: {e}")

    def set_rate(self, rate: int):
        """
        Изменить скорость речи
        
        Args:
            rate (int): Скорость (100-300, оптимально 150-200)
        """
        self.engine.setProperty('rate', rate)
        print(f"🔊 Скорость речи изменена на {rate}")

    def set_volume(self, volume: float):
        """
        Изменить громкость
        
        Args:
            volume (float): Громкость (0.0 - 1.0)
        """
        volume = max(0.0, min(1.0, volume))
        self.engine.setProperty('volume', volume)
        print(f"🔊 Громкость изменена на {volume}")

    def get_voices(self) -> list:
        """
        Получить список всех доступных голосов
        
        Returns:
            list: Список словарей с информацией о голосах
        """
        voices = self.engine.getProperty('voices')
        return [
            {
                'id': voice.id,
                'name': voice.name,
                'languages': voice.languages,
                'gender': getattr(voice, 'gender', 'Unknown')
            }
            for voice in voices
        ]

    def set_voice_by_name(self, name: str):
        """
        Установить голос по имени
        
        Args:
            name (str): Часть имени голоса (например, 'Pavel' или 'David')
        """
        voices = self.engine.getProperty('voices')
        name_lower = name.lower()
        
        for voice in voices:
            if name_lower in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                print(f"✅ Голос изменён на: {voice.name}")
                return True
        
        print(f"❌ Голос '{name}' не найден")
        return False


# ═══════════════════════════════════════
# ТЕСТИРОВАНИЕ
# ═══════════════════════════════════════

if __name__ == "__main__":
    print("=" * 50)
    print("Тестирование TTS")
    print("=" * 50)
    
    tts = TTS()
    
    print("\n🔊 Доступные голоса:")
    for i, voice in enumerate(tts.get_voices(), 1):
        print(f"{i}. {voice['name']}")
        print(f"   ID: {voice['id']}")
        print(f"   Языки: {voice['languages']}")
        print(f"   Пол: {voice['gender']}\n")
    
    print("\n🎤 Тестовая фраза:")
    tts.say("Приветствую. Я Джарвис, ваш голосовой ассистент.")
    
    print("\n✅ Тестирование завершено")