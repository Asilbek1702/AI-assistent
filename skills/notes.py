# skills/notes.py
import json
import os
from datetime import datetime


class NotesSkill:
    def __init__(self, tts=None):
        self.tts = tts
        self.notes_file = "data/notes.json"
        self.notes = self._load_notes()
        
        self.keywords = {
            'create': ['запиши заметку', 'создай заметку', 'новая заметка'],
            'read': ['прочитай заметки', 'покажи заметки', 'мои заметки'],
            'delete': ['удали заметку', 'очисти заметки']
        }

    def can_handle(self, command: str) -> bool:
        command = command.lower()
        for category in self.keywords.values():
            if any(keyword in command for keyword in category):
                return True
        return False

    def execute(self, command: str):
        command = command.lower()
        
        # Создать заметку
        if any(word in command for word in self.keywords['create']):
            text = self._extract_note(command, self.keywords['create'])
            self.create_note(text)
        
        # Прочитать заметки
        elif any(word in command for word in self.keywords['read']):
            self.read_notes()
        
        # Удалить заметки
        elif any(word in command for word in self.keywords['delete']):
            self.delete_notes()

    def _extract_note(self, command: str, keywords: list) -> str:
        """Извлекает текст заметки"""
        for keyword in keywords:
            if keyword in command:
                note = command.split(keyword, 1)[-1].strip()
                return note
        return command

    def create_note(self, text: str):
        """Создаёт новую заметку"""
        if not text:
            msg = "Что записать?"
            print(f"⚠️ {msg}")
            if self.tts:
                self.tts.say(msg)
            return
        
        note = {
            'text': text,
            'time': datetime.now().isoformat()
        }
        
        self.notes.append(note)
        self._save_notes()
        
        msg = "Заметка сохранена"
        print(f"📝 {msg}: {text}")
        if self.tts:
            self.tts.say(msg)

    def read_notes(self):
        """Читает все заметки"""
        if not self.notes:
            msg = "Заметок нет"
            print(f"📝 {msg}")
            if self.tts:
                self.tts.say(msg)
            return
        
        print(f"📝 Всего заметок: {len(self.notes)}")
        for i, note in enumerate(self.notes, 1):
            print(f"  {i}. {note['text']}")
        
        if self.tts:
            self.tts.say(f"У вас {len(self.notes)} заметок")

    def delete_notes(self):
        """Удаляет все заметки"""
        self.notes = []
        self._save_notes()
        
        msg = "Все заметки удалены"
        print(f"🗑️ {msg}")
        if self.tts:
            self.tts.say(msg)

    def _load_notes(self):
        """Загружает заметки из файла"""
        if not os.path.exists(self.notes_file):
            return []
        
        try:
            with open(self.notes_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []

    def _save_notes(self):
        """Сохраняет заметки в файл"""
        os.makedirs(os.path.dirname(self.notes_file), exist_ok=True)
        with open(self.notes_file, 'w', encoding='utf-8') as f:
            json.dump(self.notes, f, ensure_ascii=False, indent=2)