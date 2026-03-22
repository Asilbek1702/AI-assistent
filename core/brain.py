# core/brain.py
from __future__ import annotations  # ИСПРАВЛЕНО: совместимость с Python 3.9
from typing import Optional


class Brain:
    def __init__(self, llm, memory):
        self.llm = llm
        self.memory = memory

        self._command_keywords = [
            "который", "час", "время", "дата", "число", "день", "сколько",
            "открой", "закрой", "запусти", "включи", "выключи", "останови",
            "найди", "поищи", "загугли", "видео",
            "музыку", "песню",
            "запиши", "заметку", "прочитай", "удали",
            "отправь", "пришли", "сообщение", "письмо", "телеграм", "email",
            "кликни", "напиши", "прокрути", "скриншот",
            "погода", "погоду", "температура",
            "последняя", "частые", "команды", "знаешь", "память",
            "таймер", "напомни",
            "привет", "здравствуй", "спасибо", "шутку", "дела",
        ]

        self._important_keywords = [
            "меня зовут", "я работаю", "мне нравится", "не люблю",
            "хочу научиться", "моя цель", "я живу", "мой возраст",
            "планирую", "мечтаю", "предпочитаю", "люблю",
            "я из", "я учусь", "моя профессия",
        ]

    # ──────────────────────────────────────────
    def decide(self, text: str, active: bool) -> str:
        text_lower = text.lower()

        if not active:
            if "джарвис" in text_lower or "jarvis" in text_lower:
                return "WAKE"
            return "IGNORE"

        if any(w in text_lower for w in ["выключись", "стоп", "спать", "засыпай", "выход"]):
            return "SLEEP"

        if len(text.split()) < 2 and not any(
            w in text_lower for w in ["час", "дата", "время"]
        ):
            return "IGNORE"

        if any(kw in text_lower for kw in self._command_keywords):
            return "COMMAND"

        # AI только для длинных неизвестных фраз
        if len(text.split()) > 6:
            return self._ai_decide(text)

        return "COMMAND"

    def _ai_decide(self, text: str) -> str:
        try:
            prompt = (
                f'Фраза: "{text}"\n\n'
                "Это команда или мусор?\n"
                "- COMMAND: вопрос, команда, просьба\n"
                "- IGNORE: мусор, междометия\n\n"
                "Ответь ОДНИМ словом: COMMAND / IGNORE"
            )
            answer = self.llm.ask(prompt, timeout=3).strip().upper()
            return "COMMAND" if "COMMAND" in answer else "IGNORE"
        except Exception:
            return "COMMAND"  # fallback: лучше лишний раз обработать

    # ──────────────────────────────────────────
    def is_important(self, text: str) -> bool:
        """Быстрая проверка по ключевым словам."""
        text_lower = text.lower()
        return any(kw in text_lower for kw in self._important_keywords)

    def classify_memory(self, text: str) -> Optional[str]:
        """
        ИСПРАВЛЕНО: classify_memory вызывается только если is_important() == True.
        Это убирает лишние AI-запросы для 95% команд.
        """
        if not self.is_important(text):
            return None

        text_lower = text.lower()

        fact_kw  = ["меня зовут", "мое имя", "я работаю", "я живу", "мне лет", "я из", "я учусь"]
        goal_kw  = ["хочу научиться", "хочу купить", "моя цель", "планирую", "собираюсь", "мечтаю"]
        pref_kw  = ["мне нравится", "не люблю", "предпочитаю", "люблю", "обожаю", "ненавижу"]

        if any(kw in text_lower for kw in fact_kw):
            return "FACT"
        if any(kw in text_lower for kw in goal_kw):
            return "GOAL"
        if any(kw in text_lower for kw in pref_kw):
            return "PREFERENCE"

        # AI только если ни одно ключевое слово не сработало, но is_important дал True
        if len(text.split()) > 5:
            try:
                prompt = (
                    f'Определи категорию: "{text}"\n\n'
                    "FACT / GOAL / PREFERENCE / NONE\n"
                    "Ответь ОДНИМ словом."
                )
                answer = self.llm.ask(prompt, timeout=3).strip().upper()
                if answer in ("FACT", "GOAL", "PREFERENCE"):
                    return answer
            except Exception:
                pass

        return None
