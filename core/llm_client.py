# core/llm_client.py
import requests


class LLMClient:
    def __init__(self, model="mistral", host="http://localhost:11434"):
        self.model = model
        self.host = host
        self.api_url = f"{host}/api/generate"
        self.chat_url = f"{host}/api/chat"
        self.conversation_history = []

    def is_available(self):
        """Проверяет, доступен ли Ollama"""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False

    def ask(self, prompt: str, use_history=False) -> str:
        """Простой запрос без истории"""
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }

            response = requests.post(
                self.api_url,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()
            else:
                return ""
        except Exception as e:
            print(f"❌ Ошибка LLM: {e}")
            return ""

    def chat(self, message: str, system_prompt=None):
        """Отправляет сообщение в чат с историей"""
        try:
            # Добавляем системный промпт при первом сообщении
            if system_prompt and len(self.conversation_history) == 0:
                self.conversation_history.append({
                    "role": "system",
                    "content": system_prompt
                })

            # Добавляем сообщение пользователя
            self.conversation_history.append({
                "role": "user",
                "content": message
            })

            payload = {
                "model": self.model,
                "messages": self.conversation_history,
                "stream": False
            }

            response = requests.post(
                self.chat_url,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                assistant_message = result.get('message', {}).get('content', '').strip()

                # Добавляем ответ ассистента в историю
                self.conversation_history.append({
                    "role": "assistant",
                    "content": assistant_message
                })

                return assistant_message
            else:
                return ""
        except Exception as e:
            print(f"❌ Ошибка LLM: {e}")
            return ""

    def clear_history(self):
        """Очищает историю разговора"""
        self.conversation_history = []