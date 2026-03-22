from datetime import datetime


class JarvisState:
    """Управляет состоянием Jarvis"""

    def __init__(self):
        self.reset(full=True)

    def reset(self, full=False):
        self.active = False
        self.listening = False
        self.owner_verified = False

        self.session_start = None
        self.last_command_time = None
        self.commands_count = 0 if full else self.commands_count

    def activate(self):
        self.active = True
        self.session_start = datetime.now()
        self.commands_count = 0
        print(f"🟢 Jarvis активирован в {self.session_start.strftime('%H:%M:%S')}")

    def deactivate(self):
        self.active = False

        if self.session_start:
            duration = datetime.now() - self.session_start
            print(f"🔴 Сессия завершена. Длительность: {duration}")

        print(f"📊 Выполнено команд: {self.commands_count}")
        self.session_start = None

    def start_listening(self):
        self.listening = True

    def stop_listening(self):
        self.listening = False

    def verify_owner(self):
        self.owner_verified = True

    def increment_commands(self):
        self.commands_count += 1
        self.last_command_time = datetime.now()

    def get_uptime(self):
        if not self.session_start:
            return None
        return datetime.now() - self.session_start

    def get_stats(self):
        return {
            "active": self.active,
            "listening": self.listening,
            "owner_verified": self.owner_verified,
            "commands_count": self.commands_count,
            "uptime": self.get_uptime(),
            "last_command": self.last_command_time,
        }
