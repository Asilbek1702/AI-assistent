# core/brain.py

class Brain:
    def __init__(self, llm, memory):
        self.llm = llm
        self.memory = memory

    def decide(self, text: str, active: bool) -> str:
        """
        🚀 БЫСТРОЕ принятие решений (без AI для простых случаев)
        """
        text_lower = text.lower()
        
        # ═══════════════════════════════════════
        # БЫСТРЫЕ ПРАВИЛА (БЕЗ AI) - МГНОВЕННО!
        # ═══════════════════════════════════════
        
        # Если спит
        if not active:
            if "джарвис" in text_lower or "jarvis" in text_lower:
                return "WAKE"
            return "IGNORE"
        
        # Если активен - команды на выключение
        if any(word in text_lower for word in ["выключись", "стоп", "спать", "засыпай", "выход"]):
            return "SLEEP"
        
        # Явный мусор (короткие фразы без смысла)
        if len(text.split()) < 2 and not any(word in text_lower for word in ["час", "дата", "время"]):
            return "IGNORE"
        
        # Очевидные команды (БЕЗ AI - мгновенно!)
        command_keywords = [
            # Время и дата
            "который", "час", "время", "дата", "число", "день", "сколько",
            # Система
            "открой", "закрой", "запусти", "включи", "выключи", "останови",
            # Поиск
            "найди", "поищи", "загугли", "википедия", "видео",
            # Музыка
            "музыку", "песню", "включи",
            # Заметки
            "запиши", "заметку", "прочитай", "удали",
            # Сообщения
            "отправь", "пришли", "сообщение", "письмо", "телеграм", "email",
            # Управление
            "кликни", "напиши", "прокрути", "скриншот",
            # Погода
            "погода", "погоду", "температура",
            # Память
            "последняя", "частые", "команды", "знаешь", "память",
            # Таймер
            "таймер", "напомни",
            # Приветствия и диалоги
            "привет", "здравствуй", "спасибо", "шутку", "дела"
        ]
        
        if any(keyword in text_lower for keyword in command_keywords):
            return "COMMAND"
        
        # ═══════════════════════════════════════
        # ТОЛЬКО ДЛЯ СЛОЖНЫХ СЛУЧАЕВ - СПРОСИМ AI
        # ═══════════════════════════════════════
        
        # Если фраза длинная и сложная - спросим AI
        if len(text.split()) > 6:
            try:
                prompt = f"""
Фраза: "{text}"

Это команда или мусор?
- COMMAND: если это вопрос, команда или просьба
- IGNORE: если это мусор (междометия, эмоции без смысла)

Ответь ОДНИМ словом: COMMAND / IGNORE
"""
                answer = self.llm.ask(prompt).strip().upper()
                if "COMMAND" in answer:
                    return "COMMAND"
                elif "IGNORE" in answer:
                    return "IGNORE"
            except Exception as e:
                print(f"⚠️ Ошибка AI: {e}")
                # Если AI недоступен - считаем командой
                return "COMMAND"
        
        # По умолчанию - команда (безопаснее)
        return "COMMAND"

    def classify_memory(self, text: str) -> str | None:
        """
        🚀 БЫСТРАЯ классификация (правила вместо AI)
        Возвращает: FACT | GOAL | PREFERENCE | None
        """
        text_lower = text.lower()
        
        # ═══════════════════════════════════════
        # БЫСТРЫЕ ПРАВИЛА (БЕЗ AI)
        # ═══════════════════════════════════════
        
        # FACT (факты о пользователе)
        fact_keywords = [
            "меня зовут", "мое имя", "я работаю", "я живу", 
            "мне лет", "мой возраст", "я из", "я учусь",
            "моя профессия", "я программист", "я студент"
        ]
        if any(keyword in text_lower for keyword in fact_keywords):
            return "FACT"
        
        # GOAL (цели пользователя)
        goal_keywords = [
            "хочу научиться", "хочу купить", "моя цель", 
            "планирую", "собираюсь", "мечтаю", "хочу выучить",
            "нужно сделать", "надо"
        ]
        if any(keyword in text_lower for keyword in goal_keywords):
            return "GOAL"
        
        # PREFERENCE (предпочтения)
        pref_keywords = [
            "мне нравится", "не люблю", "предпочитаю", 
            "люблю", "обожаю", "ненавижу", "нравится",
            "любимый", "не нравится"
        ]
        if any(keyword in text_lower for keyword in pref_keywords):
            return "PREFERENCE"
        
        # ═══════════════════════════════════════
        # ДЛЯ СЛОЖНЫХ СЛУЧАЕВ - СПРОСИМ AI
        # ═══════════════════════════════════════
        
        # Если фраза длинная - попробуем AI
        if len(text.split()) > 5:
            try:
                prompt = f"""
Определи категорию информации:

Фраза: "{text}"

Категории:
- FACT: факт о пользователе (имя, работа, место жительства)
- GOAL: цель пользователя
- PREFERENCE: предпочтение (нравится/не нравится)
- NONE: обычная команда, не нужно сохранять

Ответь ОДНИМ словом: FACT / GOAL / PREFERENCE / NONE
"""
                answer = self.llm.ask(prompt).strip().upper()
                
                if answer in ("FACT", "GOAL", "PREFERENCE"):
                    return answer
            except Exception as e:
                print(f"⚠️ Ошибка AI: {e}")
        
        # По умолчанию - не сохраняем
        return None

    def is_important(self, text: str) -> bool:
        """
        Быстрая проверка: важна ли фраза
        """
        keywords = [
            "меня зовут", "я работаю", "мне нравится", "не люблю",
            "хочу научиться", "моя цель", "я живу", "мой возраст",
            "планирую", "мечтаю", "предпочитаю", "люблю"
        ]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in keywords)