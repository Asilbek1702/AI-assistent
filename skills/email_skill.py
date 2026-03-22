# skills/email_skill.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import (
    EMAIL_ADDRESS, 
    EMAIL_PASSWORD, 
    EMAIL_SMTP_SERVER, 
    EMAIL_SMTP_PORT,
    EMAIL_DEFAULT_RECIPIENT
)


class EmailSkill:
    def __init__(self, tts=None):
        self.tts = tts
        self.email = EMAIL_ADDRESS
        self.password = EMAIL_PASSWORD
        self.smtp_server = EMAIL_SMTP_SERVER
        self.smtp_port = EMAIL_SMTP_PORT
        self.default_recipient = EMAIL_DEFAULT_RECIPIENT
        
        if not all([self.email, self.password]):
            print("⚠️ Email не настроен. Добавь данные в config.py")
        
        self.keywords = {
            'send': ['отправь письмо', 'пришли письмо', 'отправь email'],
            'send_to': ['отправь письмо на', 'пришли на почту']
        }

    def can_handle(self, command: str) -> bool:
        if not self.email or not self.password:
            return False
        
        command = command.lower()
        for category in self.keywords.values():
            if any(keyword in command for keyword in category):
                return True
        return False

    def execute(self, command: str):
        command_lower = command.lower()
        
        # Отправить на дефолтный email
        if any(word in command_lower for word in self.keywords['send']):
            message = self._extract_message(command, self.keywords['send'])
            self.send_email(self.default_recipient, "Сообщение от Jarvis", message)
        
        # Отправить на конкретный email
        elif any(word in command_lower for word in self.keywords['send_to']):
            parts = self._parse_send_to(command)
            if parts:
                recipient, message = parts
                self.send_email(recipient, "Сообщение от Jarvis", message)

    def _extract_message(self, command: str, keywords: list) -> str:
        """Извлекает текст сообщения"""
        for keyword in keywords:
            if keyword in command:
                message = command.split(keyword, 1)[-1].strip()
                return message
        return command

    def _parse_send_to(self, command: str):
        """
        Парсит команду вида: "отправь письмо на email@example.com текст"
        Возвращает: (email, message)
        """
        try:
            # Ищем email (содержит @)
            words = command.split()
            email = None
            message_start_idx = None
            
            for i, word in enumerate(words):
                if '@' in word and '.' in word:
                    email = word
                    message_start_idx = i + 1
                    break
            
            if email and message_start_idx:
                message = ' '.join(words[message_start_idx:])
                return (email, message)
            
            return None
        except:
            return None

    def send_email(self, to_email: str, subject: str, body: str):
        """Отправляет email"""
        if not self.email or not self.password:
            msg = "Email не настроен"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return

        if not body:
            msg = "Что отправить?"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return

        try:
            # Создаём письмо
            msg = MIMEMultipart()
            msg['From'] = self.email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # Отправляем через SMTP
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()  # Шифрование
                server.login(self.email, self.password)
                server.send_message(msg)
            
            message = f"Письмо отправлено на {to_email}"
            print(f"📧 {message}")
            if self.tts:
                self.tts.say("Письмо отправлено")
                
        except smtplib.SMTPAuthenticationError:
            print("❌ Ошибка авторизации. Проверь email и пароль в config.py")
            if self.tts:
                self.tts.say("Ошибка авторизации email")
        except Exception as e:
            print(f"❌ Ошибка отправки email: {e}")
            if self.tts:
                self.tts.say("Не удалось отправить письмо")