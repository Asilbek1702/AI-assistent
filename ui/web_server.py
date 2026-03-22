# ui/web_server.py
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import threading
from datetime import datetime
from ui.chat_manager import ChatManager
from core.llm_client import LLMClient


class JarvisWebServer:
    def __init__(self, jarvis_instance, host='127.0.0.1', port=5000):
        import os
        template_folder = os.path.join(os.path.dirname(__file__), 'templates')
        self.app = Flask(__name__, template_folder=template_folder)
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        self.jarvis = jarvis_instance
        self.host = host
        self.port = port

        self.chat_manager = ChatManager()
        self.llm = LLMClient()

        self._setup_routes()
        self._setup_socketio()

    def _setup_routes(self):
        @self.app.route('/')
        def index():
            return render_template('index.html')

        @self.app.route('/api/today-chat')
        def get_today_chat():
            return jsonify(self.chat_manager.get_today_chat())

        @self.app.route('/api/all-chats')
        def get_all_chats():
            return jsonify(self.chat_manager.get_all_chats())

        @self.app.route('/api/chat/<date>')
        def get_chat_by_date(date):
            chat = self.chat_manager.get_chat_by_date(date)
            if chat:
                return jsonify(chat)
            return jsonify({'error': 'Chat not found'}), 404

        @self.app.route('/api/statistics')
        def get_statistics():
            return jsonify(self.chat_manager.get_statistics())

        @self.app.route('/api/cleanup', methods=['POST'])
        def cleanup_chats():
            self.chat_manager.cleanup_old_chats(self.llm)
            return jsonify({'success': True})

    def _setup_socketio(self):
        @self.socketio.on('connect')
        def handle_connect():
            print('🌐 Клиент подключился к UI')
            emit('status', {'active': self.jarvis.active})

        @self.socketio.on('disconnect')
        def handle_disconnect():
            print('🌐 Клиент отключился от UI')

    def broadcast_message(self, role: str, content: str):
        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat(),
        }
        self.socketio.emit('new_message', message)
        self.chat_manager.add_message(role, content)

    # ИСПРАВЛЕНО: было broadcast_status(self, category, active) — два аргумента.
    # В jarvis.py вызов: self.web_server.broadcast_status(True/False) — один аргумент.
    # Сигнатура приведена в соответствие.
    def broadcast_status(self, active: bool):
        self.socketio.emit('status', {'active': active})

    def run(self):
        def _run():
            print(f"🌐 UI запущен: http://{self.host}:{self.port}")
            self.socketio.run(
                self.app, host=self.host, port=self.port,
                debug=False, allow_unsafe_werkzeug=True,
            )
        threading.Thread(target=_run, daemon=True).start()
