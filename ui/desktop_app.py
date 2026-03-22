# ui/desktop_app.py
import customtkinter as ctk
from datetime import datetime, date, timedelta
import threading
from ui.chat_manager import ChatManager


class JarvisDesktopApp:
    def __init__(self, jarvis_instance):
        self.jarvis = jarvis_instance
        self.chat_manager = ChatManager()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.root = ctk.CTk()
        self.root.title("Jarvis AI Assistant")
        self.root.geometry("900x700")
        self.root.minsize(700, 500)

        self._create_ui()

    def _create_ui(self):
        # ── Верхняя панель ──────────────────────────────
        top = ctk.CTkFrame(self.root, height=60, corner_radius=0)
        top.pack(fill="x")
        top.pack_propagate(False)

        ctk.CTkLabel(top, text="🤖 JARVIS AI Assistant",
                     font=("Segoe UI", 20, "bold")).pack(side="left", padx=20, pady=15)

        status_frame = ctk.CTkFrame(top, fg_color="transparent")
        status_frame.pack(side="right", padx=20, pady=15)

        self.status_indicator = ctk.CTkLabel(
            status_frame, text="●", font=("Segoe UI", 20), text_color="gray")
        self.status_indicator.pack(side="left", padx=5)

        self.status_label = ctk.CTkLabel(
            status_frame, text="Ожидание", font=("Segoe UI", 14))
        self.status_label.pack(side="left", padx=5)

        # ── Сайдбар ─────────────────────────────────────
        sidebar = ctk.CTkFrame(self.root, width=250, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="📅 История чатов",
                     font=("Segoe UI", 16, "bold")).pack(pady=20, padx=15)

        stats = self.chat_manager.get_statistics()
        stats_frame = ctk.CTkFrame(sidebar)
        stats_frame.pack(pady=10, padx=15, fill="x")

        self.stat_important = ctk.CTkLabel(
            stats_frame, text=f"⭐ Важных: {stats['important']}", font=("Segoe UI", 11))
        self.stat_important.pack(pady=2)

        self.stat_daily = ctk.CTkLabel(
            stats_frame, text=f"📊 Ежедневных: {stats['daily']}", font=("Segoe UI", 11))
        self.stat_daily.pack(pady=2)

        self.stat_total = ctk.CTkLabel(
            stats_frame, text=f"📁 Всего: {stats['total']}", font=("Segoe UI", 11))
        self.stat_total.pack(pady=2)

        ctk.CTkButton(
            sidebar, text="🧹 Очистить неважные",
            command=self.cleanup_chats,
            fg_color="#ff6b6b", hover_color="#ee5a52"
        ).pack(pady=10, padx=15, fill="x")

        self.chat_list = ctk.CTkScrollableFrame(sidebar)
        self.chat_list.pack(fill="both", expand=True, padx=15, pady=10)
        self.load_chat_history()

        # ── Главная область ──────────────────────────────
        main = ctk.CTkFrame(self.root, corner_radius=0)
        main.pack(side="right", fill="both", expand=True)

        self.messages_frame = ctk.CTkScrollableFrame(main, fg_color="transparent")
        self.messages_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self.load_today_chat()

        # ── Поле ввода ───────────────────────────────────
        input_frame = ctk.CTkFrame(main, height=100, corner_radius=0)
        input_frame.pack(fill="x", side="bottom")
        input_frame.pack_propagate(False)

        self.input_box = ctk.CTkTextbox(
            input_frame, height=60, font=("Segoe UI", 13), wrap="word")
        self.input_box.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        self.input_box.bind("<Return>", lambda e: (self.send_message(), "break")[1])
        self.input_box.bind("<Shift-Return>", lambda e: None)

        ctk.CTkButton(
            input_frame, text="Отправить", width=100, height=60,
            font=("Segoe UI", 14, "bold"), command=self.send_message,
            fg_color="#4CAF50", hover_color="#45a049"
        ).pack(side="right", padx=(0, 20), pady=20)

    # ── Публичные методы ──────────────────────────────────

    def add_message(self, role: str, content: str):
        """Потокобезопасное добавление сообщения (вызывается из любого потока)."""
        self.root.after(0, self._add_message_ui, role, content)

    def update_status(self, active: bool):
        self.root.after(0, self._update_status_ui, active)

    def run(self):
        print("🖥️ Desktop UI запущен")
        self.root.mainloop()

    # ── Внутренние методы ─────────────────────────────────

    def _add_message_ui(self, role: str, content: str):
        frame = ctk.CTkFrame(
            self.messages_frame,
            fg_color="#3b3b3b" if role == "user" else "#2b2b2b",
            corner_radius=15,
        )
        frame.pack(anchor="e" if role == "user" else "w", pady=5, padx=10, fill="x")

        ctk.CTkLabel(
            frame,
            text="Вы" if role == "user" else "Jarvis",
            font=("Segoe UI", 11, "bold"),
            text_color="#4CAF50" if role == "user" else "#2196F3",
        ).pack(anchor="w", padx=15, pady=(10, 5))

        ctk.CTkLabel(
            frame, text=content, font=("Segoe UI", 13),
            wraplength=600, justify="left",
        ).pack(anchor="w", padx=15, pady=(0, 5))

        ctk.CTkLabel(
            frame, text=datetime.now().strftime("%H:%M"),
            font=("Segoe UI", 10), text_color="gray",
        ).pack(anchor="e", padx=15, pady=(0, 10))

        self.root.after(100, lambda: self.messages_frame._parent_canvas.yview_moveto(1.0))

    def _update_status_ui(self, active: bool):
        if active:
            self.status_indicator.configure(text_color="#4CAF50")
            self.status_label.configure(text="Активен")
        else:
            self.status_indicator.configure(text_color="gray")
            self.status_label.configure(text="Ожидание")

    def send_message(self):
        msg = self.input_box.get("1.0", "end-1c").strip()
        if not msg:
            return
        self.input_box.delete("1.0", "end")
        self.add_message("user", msg)
        self.chat_manager.add_message("user", msg)
        threading.Thread(target=self.jarvis.process_text, args=(msg,), daemon=True).start()

    def load_today_chat(self):
        for m in self.chat_manager.get_today_chat().get("messages", []):
            self._add_message_ui(m["role"], m["content"])

    def load_chat_history(self):
        for w in self.chat_list.winfo_children():
            w.destroy()
        for chat in self.chat_manager.get_all_chats()[:10]:
            self._create_chat_item(chat)

    def _create_chat_item(self, chat: dict):
        frame = ctk.CTkFrame(self.chat_list)
        frame.pack(fill="x", pady=5)

        ctk.CTkLabel(
            frame, text=self._format_date(chat["date"]),
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", padx=10, pady=(5, 2))

        msgs = chat.get("messages", [])
        if msgs:
            preview = msgs[-1]["content"][:50] + "..."
            ctk.CTkLabel(
                frame, text=preview, font=("Segoe UI", 10), text_color="gray",
            ).pack(anchor="w", padx=10, pady=(0, 5))

        importance = chat.get("importance")
        if importance:
            color_map = {"important": "#f44336", "daily": "#ff9800", "unimportant": "#9e9e9e"}
            text_map  = {"important": "⭐ Важный", "daily": "📊 Ежедневный", "unimportant": "📁 Неважный"}
            ctk.CTkLabel(
                frame,
                text=text_map.get(importance, ""),
                font=("Segoe UI", 9),
                text_color=color_map.get(importance, "gray"),
            ).pack(anchor="w", padx=10, pady=(0, 5))

    def _format_date(self, date_str: str) -> str:
        # ИСПРАВЛЕНО: replace(day=today.day-1) ломалось в начале месяца
        chat_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        today = date.today()
        yesterday = today - timedelta(days=1)   # правильный способ

        if chat_date == today:
            return "Сегодня"
        if chat_date == yesterday:
            return "Вчера"
        return chat_date.strftime("%d %B")

    def cleanup_chats(self):
        from core.llm_client import LLMClient
        self.chat_manager.cleanup_old_chats(LLMClient())
        self.load_chat_history()
        self.update_statistics()

    def update_statistics(self):
        stats = self.chat_manager.get_statistics()
        self.stat_important.configure(text=f"⭐ Важных: {stats['important']}")
        self.stat_daily.configure(text=f"📊 Ежедневных: {stats['daily']}")
        self.stat_total.configure(text=f"📁 Всего: {stats['total']}")
