# ui/chat_manager.py
"""
Управление историей чатов
- Создаёт новый чат каждый день
- Классифицирует важность
- Удаляет неважные чаты
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path


class ChatManager:
    def __init__(self, chats_dir="data/chats"):
        self.chats_dir = chats_dir
        os.makedirs(self.chats_dir, exist_ok=True)
        
    def get_today_chat_file(self):
        """Возвращает путь к чату сегодняшнего дня"""
        today = datetime.now().strftime("%Y-%m-%d")
        return os.path.join(self.chats_dir, f"{today}.json")
    
    def get_chat_file_by_date(self, date_str):
        """Возвращает путь к чату по дате"""
        return os.path.join(self.chats_dir, f"{date_str}.json")
    
    def add_message(self, role, content):
        """
        Добавляет сообщение в сегодняшний чат
        role: 'user' или 'assistant'
        content: текст сообщения
        """
        chat_file = self.get_today_chat_file()
        
        # Загружаем существующий чат или создаём новый
        if os.path.exists(chat_file):
            with open(chat_file, 'r', encoding='utf-8') as f:
                chat_data = json.load(f)
        else:
            chat_data = {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "created_at": datetime.now().isoformat(),
                "messages": [],
                "importance": None  # Будет вычислено в конце дня
            }
        
        # Добавляем сообщение
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        chat_data["messages"].append(message)
        
        # Сохраняем
        with open(chat_file, 'w', encoding='utf-8') as f:
            json.dump(chat_data, f, ensure_ascii=False, indent=2)
    
    def get_today_chat(self):
        """Получает чат сегодняшнего дня"""
        chat_file = self.get_today_chat_file()
        
        if os.path.exists(chat_file):
            with open(chat_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # Если чата нет - возвращаем пустой
        return {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "created_at": datetime.now().isoformat(),
            "messages": [],
            "importance": None
        }
    
    def get_chat_by_date(self, date_str):
        """Получает чат по дате"""
        chat_file = self.get_chat_file_by_date(date_str)
        
        if os.path.exists(chat_file):
            with open(chat_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def get_all_chats(self):
        """Возвращает список всех чатов (сортированный по дате)"""
        chats = []
        
        for filename in os.listdir(self.chats_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.chats_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    chat = json.load(f)
                    chats.append(chat)
        
        # Сортируем по дате (новые первыми)
        chats.sort(key=lambda x: x['date'], reverse=True)
        return chats
    
    def calculate_importance(self, chat_data, llm_client):
        """
        Вычисляет важность чата с помощью AI
        Возвращает: 'important', 'daily', 'unimportant'
        """
        messages = chat_data.get('messages', [])
        
        if not messages:
            return 'unimportant'
        
        # Собираем текст всех сообщений
        conversation_text = "\n".join([
            f"{msg['role']}: {msg['content']}" 
            for msg in messages
        ])
        
        prompt = f"""
Проанализируй этот разговор за день и определи его важность.

РАЗГОВОР:
{conversation_text}

КРИТЕРИИ:
- IMPORTANT (важный): содержит важные факты, цели, решения, планы, личную информацию
- DAILY (ежедневный): обычные вопросы (время, погода, простые команды), но с некоторым контекстом
- UNIMPORTANT (неважный): только технические команды без контекста (открой браузер, который час)

Ответь ТОЛЬКО одним словом: IMPORTANT / DAILY / UNIMPORTANT
"""
        
        try:
            answer = llm_client.ask(prompt).strip().upper()
            
            if "IMPORTANT" in answer:
                return "important"
            elif "DAILY" in answer:
                return "daily"
            else:
                return "unimportant"
        except:
            # Если AI недоступен, считаем по количеству сообщений
            if len(messages) > 20:
                return "daily"
            elif len(messages) > 5:
                return "daily"
            else:
                return "unimportant"
    
    def cleanup_old_chats(self, llm_client):
        """
        Очищает старые неважные чаты
        Запускается в конце каждого дня
        """
        print("\n🧹 Анализ и очистка чатов...")
        
        chats = self.get_all_chats()
        today = datetime.now().date()
        
        for chat in chats:
            chat_date = datetime.strptime(chat['date'], "%Y-%m-%d").date()
            
            # Пропускаем сегодняшний чат
            if chat_date == today:
                continue
            
            # Если важность не определена - определяем
            if chat.get('importance') is None:
                importance = self.calculate_importance(chat, llm_client)
                chat['importance'] = importance
                
                # Сохраняем обновлённую важность
                chat_file = self.get_chat_file_by_date(chat['date'])
                with open(chat_file, 'w', encoding='utf-8') as f:
                    json.dump(chat, f, ensure_ascii=False, indent=2)
                
                print(f"📊 {chat['date']}: {importance.upper()}")
            
            # Удаляем неважные чаты старше 1 дня
            if chat.get('importance') == 'unimportant':
                days_old = (today - chat_date).days
                
                if days_old >= 1:
                    chat_file = self.get_chat_file_by_date(chat['date'])
                    os.remove(chat_file)
                    print(f"🗑️ Удалён: {chat['date']} (неважный, {days_old} дней назад)")
        
        print("✅ Очистка завершена\n")
    
    def get_statistics(self):
        """Возвращает статистику по чатам"""
        chats = self.get_all_chats()
        
        stats = {
            'total': len(chats),
            'important': 0,
            'daily': 0,
            'unimportant': 0,
            'total_messages': 0
        }
        
        for chat in chats:
            importance = chat.get('importance')
            if importance == 'important':
                stats['important'] += 1
            elif importance == 'daily':
                stats['daily'] += 1
            elif importance == 'unimportant':
                stats['unimportant'] += 1
            
            stats['total_messages'] += len(chat.get('messages', []))
        
        return stats