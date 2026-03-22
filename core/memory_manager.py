# core/memory_manager.py
import json
import os
from datetime import datetime
from collections import Counter


class MemoryManager:
    def __init__(self, path="data/memory.json", max_items=100):
        self.path = path
        self.max_items = max_items
        self.data = {
            "commands": [],
            "important": []
        }
        self._load()

    # ───── ОБЫЧНАЯ ПАМЯТЬ ─────
    def remember(self, text: str):
        """Сохраняет обычную команду"""
        self.data["commands"].append({
            "text": text,
            "time": datetime.now().isoformat()
        })

        if len(self.data["commands"]) > self.max_items:
            self.data["commands"].pop(0)

        self._save()

    def get_last(self):
        """Возвращает последнюю команду"""
        if not self.data["commands"]:
            return None
        return self.data["commands"][-1]["text"]

    def get_most_used(self, limit=3):
        """Возвращает самые частые команды"""
        texts = [c["text"] for c in self.data["commands"]]
        counter = Counter(texts)
        return counter.most_common(limit)

    def get_context(self, limit=5):
        """Возвращает последние N команд как контекст"""
        cmds = self.data["commands"][-limit:]
        if not cmds:
            return "Нет контекста"
        return "\n".join(f"- {c['text']}" for c in cmds)

    # ───── ВАЖНАЯ ПАМЯТЬ ─────
    def remember_important(self, text: str, category="FACT"):
        """Сохраняет важную информацию с категорией"""
        # Проверяем, есть ли уже такая запись
        for m in self.data["important"]:
            if m["text"].lower() == text.lower() and m["type"] == category:
                m["weight"] += 1
                m["time"] = datetime.now().isoformat()
                self._save()
                return

        # Добавляем новую запись
        self.data["important"].append({
            "text": text,
            "type": category,
            "weight": 1,
            "time": datetime.now().isoformat()
        })
        self._save()

    def get_important(self):
        """Возвращает все важные записи"""
        return sorted(
            self.data["important"],
            key=lambda x: x["weight"],
            reverse=True
        )

    # ───── СИСТЕМНОЕ ─────
    def clear(self):
        """Очищает всю память"""
        self.data = {"commands": [], "important": []}
        self._save()

    def clear_commands(self):
        """Очищает только команды"""
        self.data["commands"] = []
        self._save()

    def clear_important(self):
        """Очищает только важную память"""
        self.data["important"] = []
        self._save()

    def _save(self):
        """Сохраняет данные в файл"""
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def _load(self):
        """Загружает данные из файла"""
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                loaded = json.load(f)

            # Validate loaded structure and ensure required keys
            if not isinstance(loaded, dict):
                raise ValueError("memory file does not contain a JSON object")

            # Ensure 'commands' and 'important' exist and are lists
            commands = loaded.get("commands")
            important = loaded.get("important")

            self.data = {}
            self.data["commands"] = commands if isinstance(commands, list) else []
            self.data["important"] = important if isinstance(important, list) else []

            # Preserve any other keys present in the file
            for k, v in loaded.items():
                if k not in ("commands", "important"):
                    self.data[k] = v
        except Exception as e:
            print(f"⚠️ Не удалось загрузить память: {e}")
            self.data = {"commands": [], "important": []}