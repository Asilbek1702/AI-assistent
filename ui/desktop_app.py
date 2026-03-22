# ui/desktop_app.py
"""
Desktop приложение для Jarvis с GUI
"""

import customtkinter as ctk
from datetime import datetime
import threading
from ui.chat_manager import ChatManager
from PIL import Image, ImageTk
import os


class JarvisDesktopApp:
    def __init__(self, jarvis_instance):
        self.jarvis = jarvis_instance
        self.chat_manager = ChatManager()
        
        # Настройка темы
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Создаём главное окно
        self.root = ctk.CTk()
        self.root.title("Jarvis AI Assistant")
        self.root.geometry("900x700")
        
        # Устанавливаем минимальный размер
        self.root.minsize(700, 500)
        
        self._create_ui()
        
    def _create_ui(self):
        """Создаёт интерфейс"""
        
        # ═══════════════════════════════════════
        # ВЕРХНЯЯ ПАНЕЛЬ (статус)
        # ═══════════════════════════════════════
        
        self.top_frame = ctk.CTkFrame(self.root, height=60, corner_radius=0)
        self.top_frame.pack(fill="x", padx=0, pady=0)
        self.top_frame.pack_propagate(False)
        
        # Заголовок
        title_label = ctk.CTkLabel(
            self.top_frame,
            text="🤖 JARVIS AI Assistant",
            font=("Segoe UI", 20, "bold")
        )
        title_label.pack(side="left", padx=20, pady=15)
        
        # Индикатор статуса
        self.status_frame = ctk.CTkFrame(self.top_frame, fg_color="transparent")
        self.status_frame.pack(side="right", padx=20, pady=15)
        
        self.status_indicator = ctk.CTkLabel(
            self.status_frame,
            text="●",
            font=("Segoe UI", 20),
            text_color="gray"
        )
        self.status_indicator.pack(side="left", padx=5)
        
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Ожидание",
            font=("Segoe UI", 14)
        )
        self.status_label.pack(side="left", padx=5)
        
        # ═══════════════════════════════════════
        # БОКОВАЯ ПАНЕЛЬ (история)
        # ═══════════════════════════════════════
        
        self.sidebar = ctk.CTkFrame(self.root, width=250, corner_radius=0)
        self.sidebar.pack(side="left", fill="y", padx=0, pady=0)
        self.sidebar.pack_propagate(False)
        
        # Заголовок истории
        history_label = ctk.CTkLabel(
            self.sidebar,
            text="📅 История чатов",
            font=("Segoe UI", 16, "bold")
        )
        history_label.pack(pady=20, padx=15)
        
        # Статистика
        self.stats_frame = ctk.CTkFrame(self.sidebar)
        self.stats_frame.pack(pady=10, padx=15, fill="x")
        
        stats = self.chat_manager.get_statistics()
        
        self.stat_important = ctk.CTkLabel(
            self.stats_frame,
            text=f"⭐ Важных: {stats['important']}",
            font=("Segoe UI", 11)
        )
        self.stat_important.pack(pady=2)
        
        self.stat_daily = ctk.CTkLabel(
            self.stats_frame,
            text=f"📊 Ежедневных: {stats['daily']}",
            font=("Segoe UI", 11)
        )
        self.stat_daily.pack(pady=2)
        
        self.stat_total = ctk.CTkLabel(
            self.stats_frame,
            text=f"📁 Всего: {stats['total']}",
            font=("Segoe UI", 11)
        )
        self.stat_total.pack(pady=2)
        
        # Кнопка очистки
        cleanup_btn = ctk.CTkButton(
            self.sidebar,
            text="🧹 Очистить неважные",
            command=self.cleanup_chats,
            fg_color="#ff6b6b",
            hover_color="#ee5a52"
        )
        cleanup_btn.pack(pady=10, padx=15, fill="x")
        
        # Список чатов (scrollable)
        self.chat_list = ctk.CTkScrollableFrame(self.sidebar)
        self.chat_list.pack(fill="both", expand=True, padx=15, pady=10)
        
        self.load_chat_history()
        
        # ═══════════════════════════════════════
        # ГЛАВНАЯ ОБЛАСТЬ (чат)
        # ═══════════════════════════════════════
        
        self.main_frame = ctk.CTkFrame(self.root, corner_radius=0)
        self.main_frame.pack(side="right", fill="both", expand=True)
        
        # Область сообщений
        self.messages_frame = ctk.CTkScrollableFrame(
            self.main_frame,
            fg_color="transparent"
        )
        self.messages_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Загружаем сегодняшний чат
        self.load_today_chat()
        
        # ═══════════════════════════════════════
        # НИЖНЯЯ ПАНЕЛЬ (ввод текста)
        # ═══════════════════════════════════════
        
        self.input_frame = ctk.CTkFrame(self.main_frame, height=100, corner_radius=0)
        self.input_frame.pack(fill="x", padx=0, pady=0, side="bottom")
        self.input_frame.pack_propagate(False)
        
        # Поле ввода
        self.input_box = ctk.CTkTextbox(
            self.input_frame,
            height=60,
            font=("Segoe UI", 13),
            wrap="word"
        )
        self.input_box.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        
        # Bind Enter для отправки
        self.input_box.bind("<Return>", self.on_enter_pressed)
        self.input_box.bind("<Shift-Return>", self.on_shift_enter)
        
        # Кнопка отправки
        self.send_button = ctk.CTkButton(
            self.input_frame,
            text="Отправить",
            width=100,
            height=60,
            font=("Segoe UI", 14, "bold"),
            command=self.send_message,
            fg_color="#4CAF50",
            hover_color="#45a049"
        )
        self.send_button.pack(side="right", padx=(0, 20), pady=20)
    
    def on_enter_pressed(self, event):
        """Enter отправляет сообщение"""
        self.send_message()
        return "break"  # Предотвращаем добавление новой строки
    
    def on_shift_enter(self, event):
        """Shift+Enter добавляет новую строку"""
        return  # Позволяем добавить новую строку
    
    def send_message(self):
        """Отправка текстового сообщения"""
        message = self.input_box.get("1.0", "end-1c").strip()
        
        if not message:
            return
        
        # Очищаем поле ввода
        self.input_box.delete("1.0", "end")
        
        # Добавляем сообщение в чат
        self.add_message("user", message)
        
        # Сохраняем в историю
        self.chat_manager.add_message("user", message)
        
        # Обрабатываем в отдельном потоке
        threading.Thread(
            target=self._process_text_command,
            args=(message,),
            daemon=True
        ).start()
    
    def _process_text_command(self, text):
        """Обработка текстовой команды"""
        try:
            # Обрабатываем через Jarvis
            self.jarvis.process_text(text)
        except Exception as e:
            print(f"❌ Ошибка обработки: {e}")
            self.add_message("assistant", f"Ошибка: {e}")
    
    def add_message(self, role, content):
        """Добавляет сообщение в чат"""
        # Создаём фрейм для сообщения
        message_frame = ctk.CTkFrame(
            self.messages_frame,
            fg_color=("#3b3b3b" if role == "user" else "#2b2b2b"),
            corner_radius=15
        )
        
        if role == "user":
            message_frame.pack(anchor="e", pady=5, padx=10, fill="x")
        else:
            message_frame.pack(anchor="w", pady=5, padx=10, fill="x")
        
        # Метка роли
        role_label = ctk.CTkLabel(
            message_frame,
            text="Вы" if role == "user" else "Jarvis",
            font=("Segoe UI", 11, "bold"),
            text_color=("#4CAF50" if role == "user" else "#2196F3")
        )
        role_label.pack(anchor="w", padx=15, pady=(10, 5))
        
        # Текст сообщения
        content_label = ctk.CTkLabel(
            message_frame,
            text=content,
            font=("Segoe UI", 13),
            wraplength=600,
            justify="left"
        )
        content_label.pack(anchor="w", padx=15, pady=(0, 10))
        
        # Время
        time_label = ctk.CTkLabel(
            message_frame,
            text=datetime.now().strftime("%H:%M"),
            font=("Segoe UI", 10),
            text_color="gray"
        )
        time_label.pack(anchor="e", padx=15, pady=(0, 10))
        
        # Прокручиваем вниз
        self.root.after(100, self._scroll_to_bottom)
    
    def _scroll_to_bottom(self):
        """Прокручивает чат вниз"""
        self.messages_frame._parent_canvas.yview_moveto(1.0)
    
    def update_status(self, active: bool):
        """Обновляет статус Jarvis"""
        if active:
            self.status_indicator.configure(text_color="#4CAF50")
            self.status_label.configure(text="Активен")
        else:
            self.status_indicator.configure(text_color="gray")
            self.status_label.configure(text="Ожидание")
    
    def load_today_chat(self):
        """Загружает чат сегодняшнего дня"""
        chat = self.chat_manager.get_today_chat()
        
        for message in chat.get("messages", []):
            self.add_message(message["role"], message["content"])
    
    def load_chat_history(self):
        """Загружает историю чатов"""
        chats = self.chat_manager.get_all_chats()
        
        for widget in self.chat_list.winfo_children():
            widget.destroy()
        
        for chat in chats[:10]:  # Показываем последние 10
            self._create_chat_item(chat)
    
    def _create_chat_item(self, chat):
        """Создаёт элемент истории чата"""
        frame = ctk.CTkFrame(self.chat_list)
        frame.pack(fill="x", pady=5)
        
        # Дата
        date_text = self._format_date(chat["date"])
        date_label = ctk.CTkLabel(
            frame,
            text=date_text,
            font=("Segoe UI", 12, "bold")
        )
        date_label.pack(anchor="w", padx=10, pady=(5, 2))
        
        # Превью последнего сообщения
        messages = chat.get("messages", [])
        if messages:
            preview = messages[-1]["content"][:50] + "..."
            preview_label = ctk.CTkLabel(
                frame,
                text=preview,
                font=("Segoe UI", 10),
                text_color="gray"
            )
            preview_label.pack(anchor="w", padx=10, pady=(0, 5))
        
        # Важность
        importance = chat.get("importance")
        if importance:
            color_map = {
                "important": "#f44336",
                "daily": "#ff9800",
                "unimportant": "#9e9e9e"
            }
            text_map = {
                "important": "⭐ Важный",
                "daily": "📊 Ежедневный",
                "unimportant": "📁 Неважный"
            }
            
            imp_label = ctk.CTkLabel(
                frame,
                text=text_map.get(importance, ""),
                font=("Segoe UI", 9),
                text_color=color_map.get(importance, "gray")
            )
            imp_label.pack(anchor="w", padx=10, pady=(0, 5))
    
    def _format_date(self, date_str):
        """Форматирует дату"""
        from datetime import date
        chat_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        today = date.today()
        
        if chat_date == today:
            return "Сегодня"
        elif chat_date == today.replace(day=today.day - 1):
            return "Вчера"
        else:
            return chat_date.strftime("%d %B")
    
    def cleanup_chats(self):
        """Очистка неважных чатов"""
        from core.llm_client import LLMClient
        
        llm = LLMClient()
        self.chat_manager.cleanup_old_chats(llm)
        
        # Обновляем интерфейс
        self.load_chat_history()
        self.update_statistics()
    
    def update_statistics(self):
        """Обновляет статистику"""
        stats = self.chat_manager.get_statistics()
        
        self.stat_important.configure(text=f"⭐ Важных: {stats['important']}")
        self.stat_daily.configure(text=f"📊 Ежедневных: {stats['daily']}")
        self.stat_total.configure(text=f"📁 Всего: {stats['total']}")
    
   # ui/desktop_app.py
    def run(self):
        """
        Запускает приложение В ГЛАВНОМ ПОТОКЕ
        """
        print("🖥️ Desktop UI запущен")
        self.root.mainloop()  # Блокирующий вызов в главном потоке