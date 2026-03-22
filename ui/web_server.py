# ui/web_server.py
"""
Flask веб-сервер для UI
"""

from flask import Flask, render_template, jsonify, request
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
        """Настройка маршрутов"""
        
        @self.app.route('/')
        def index():
            return render_template('index.html')
        
        @self.app.route('/api/today-chat')
        def get_today_chat():
            """Получить чат сегодняшнего дня"""
            chat = self.chat_manager.get_today_chat()
            return jsonify(chat)
        
        @self.app.route('/api/all-chats')
        def get_all_chats():
            """Получить все чаты"""
            chats = self.chat_manager.get_all_chats()
            return jsonify(chats)
        
        @self.app.route('/api/chat/<date>')
        def get_chat_by_date(date):
            """Получить чат по дате"""
            chat = self.chat_manager.get_chat_by_date(date)
            if chat:
                return jsonify(chat)
            return jsonify({'error': 'Chat not found'}), 404
        
        @self.app.route('/api/statistics')
        def get_statistics():
            """Получить статистику"""
            stats = self.chat_manager.get_statistics()
            return jsonify(stats)
        
        @self.app.route('/api/cleanup', methods=['POST'])
        def cleanup_chats():
            """Запустить очистку чатов вручную"""
            self.chat_manager.cleanup_old_chats(self.llm)
            return jsonify({'success': True})
    
    def _setup_socketio(self):
        """Настройка WebSocket"""
        
        @self.socketio.on('connect')
        def handle_connect():
            print('🌐 Клиент подключился к UI')
            emit('status', {'active': self.jarvis.active})
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            print('🌐 Клиент отключился от UI')
    
    def broadcast_message(self, role, content):
        """Отправить сообщение всем подключённым клиентам"""
        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        }
        self.socketio.emit('new_message', message)
        
        # Сохраняем в историю
        self.chat_manager.add_message(role, content)
    
    def broadcast_status(self, active):
        """Отправить статус Jarvis"""
        self.socketio.emit('status', {'active': active})
    
    def run(self):
        """Запустить сервер в отдельном потоке"""
        def run_server():
            print(f"🌐 UI запущен: http://{self.host}:{self.port}")
            self.socketio.run(self.app, host=self.host, port=self.port, debug=False, allow_unsafe_werkzeug=True)
        
        thread = threading.Thread(target=run_server, daemon=True)
        thread.start()