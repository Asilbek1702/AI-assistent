# skills/smalltalk.py
import random


class SmallTalkSkill:
    def __init__(self, tts=None):
        self.tts = tts
        
        self.responses = {
            'greeting': [
                'Здравствуйте. Рад вас слышать.',
                'Приветствую вас.',
                'Добрый день. Чем могу помочь?'
            ],
            'how_are_you': [
                'Работаю. Значит — отлично.',
                'Все системы в норме.',
                'Прекрасно. Готов к работе.'
            ],
            'thank_you': [
                'Всегда пожалуйста.',
                'Рад помочь.',
                'К вашим услугам.'
            ],
            'who_are_you': [
                'Я — Джарвис. Ваш персональный голосовой ассистент.',
                'Меня зовут Джарвис. Создан помогать вам.',
                'Джарвис. Искусственный интеллект к вашим услугам.'
            ],
            'compliment': [
                'Благодарю за оценку.',
                'Стараюсь быть полезным.',
                'Приятно слышать.'
            ],
            'joke': [
                'Почему программисты путают Хэллоуин и Рождество? Потому что октябрь тридцать первое равно декабрь двадцать пятое.',
                'Хотел рассказать шутку про UDP, но не уверен, что вы её получите.',
                'Искусственный интеллект никогда не устанет делать одно и то же. В этом его плюс и минус.'
            ]
        }
        
        self.keywords = {
            'greeting': ['привет', 'здравствуй', 'добрый день', 'доброе утро', 'добрый вечер'],
            'how_are_you': ['как дела', 'как ты', 'как сам'],
            'thank_you': ['спасибо', 'благодарю', 'спс'],
            'who_are_you': ['кто ты', 'как тебя зовут', 'твоё имя'],
            'compliment': ['молодец', 'отлично', 'хорошо', 'умница'],
            'joke': ['шутка', 'расскажи шутку', 'анекдот', 'рассмеши']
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
        """Выполняет диалоговую команду"""
        command = command.lower()
        
        # Приветствие
        if any(word in command for word in self.keywords['greeting']):
            self._respond('greeting')
        
        # Как дела
        elif any(word in command for word in self.keywords['how_are_you']):
            self._respond('how_are_you')
        
        # Спасибо
        elif any(word in command for word in self.keywords['thank_you']):
            self._respond('thank_you')
        
        # Кто ты
        elif any(word in command for word in self.keywords['who_are_you']):
            self._respond('who_are_you')
        
        # Комплимент
        elif any(word in command for word in self.keywords['compliment']):
            self._respond('compliment')
        
        # Шутка
        elif any(word in command for word in self.keywords['joke']):
            self._respond('joke')
    
    def _respond(self, category: str):
        """Выбирает случайный ответ из категории"""
        response = random.choice(self.responses[category])
        print(f"💬 {response}")
        if self.tts:
            self.tts.say(response)