# skills/telegram_skill.py
import asyncio
from telegram import Bot
from telegram.error import TelegramError
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


class TelegramSkill:
    def __init__(self, tts=None):
        self.tts = tts
        self.bot_token = TELEGRAM_BOT_TOKEN
        self.chat_id = TELEGRAM_CHAT_ID
        
        if self.bot_token and self.chat_id:
            self.bot = Bot(token=self.bot_token)
        else:
            self.bot = None
            print("⚠️ Telegram не настроен. Добавь токен в config.py")
        
        self.keywords = {
            'send': ['отправь в телеграм', 'пришли в телеграм', 'телеграм сообщение'],
            'send_to': ['отправь сообщение', 'пришли сообщение']
        }

    def can_handle(self, command: str) -> bool:
        if not self.bot:
            return False
        
        command = command.lower()
        for category in self.keywords.values():
            if any(keyword in command for keyword in category):
                return True
        return False

    def execute(self, command: str):
        command_lower = command.lower()
        
        # Отправить в свой чат
        if any(word in command_lower for word in self.keywords['send']):
            message = self._extract_message(command, self.keywords['send'])
            self.send_message(message, self.chat_id)
        
        # Отправить кому-то (нужен username или chat_id)
        elif any(word in command_lower for word in self.keywords['send_to']):
            # Пример: "отправь сообщение @username привет"
            parts = self._parse_send_to(command)
            if parts:
                recipient, message = parts
                self.send_message(message, recipient)

    def _extract_message(self, command: str, keywords: list) -> str:
        """Извлекает текст сообщения"""
        for keyword in keywords:
            if keyword in command:
                message = command.split(keyword, 1)[-1].strip()
                return message
        return command

    def _parse_send_to(self, command: str):
        """
        Парсит команду вида: "отправь сообщение @username текст"
        Возвращает: (recipient, message)
        """
        try:
            # Ищем username (начинается с @)
            words = command.split()
            recipient = None
            message_start_idx = None
            
            for i, word in enumerate(words):
                if word.startswith('@'):
                    recipient = word
                    message_start_idx = i + 1
                    break
            
            if recipient and message_start_idx:
                message = ' '.join(words[message_start_idx:])
                return (recipient, message)
            
            return None
        except:
            return None

    def send_message(self, message: str, chat_id: str = None):
        """Отправляет сообщение в Telegram"""
        if not self.bot:
            msg = "Telegram не настроен"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return

        if not message:
            msg = "Что отправить?"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return

        try:
            target_chat = chat_id if chat_id else self.chat_id
            
            # Используем asyncio для отправки
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(
                self.bot.send_message(chat_id=target_chat, text=message)
            )
            loop.close()
            
            msg = "Сообщение отправлено в Telegram"
            print(f"📱 {msg}: {message}")
            if self.tts:
                self.tts.say(msg)
                
        except TelegramError as e:
            print(f"❌ Ошибка Telegram: {e}")
            if self.tts:
                self.tts.say("Не удалось отправить в Telegram")
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            if self.tts:
                self.tts.say("Ошибка отправки")