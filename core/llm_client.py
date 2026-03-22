# core/llm_client.py
import requests


class LLMClient:
    def __init__(self, model="mistral", host="http://localhost:11434"):
        self.model   = model
        self.host    = host
        self.api_url = f"{host}/api/generate"
        self.chat_url = f"{host}/api/chat"
        self.conversation_history: list[dict] = []

    def is_available(self) -> bool:
        try:
            return requests.get(f"{self.host}/api/tags", timeout=2).status_code == 200
        except Exception:
            return False

    def ask(self, prompt: str, timeout: int = 30) -> str:
        """
        Простой одиночный запрос без истории.
        timeout — максимум секунд ожидания (по умолчанию 30, для быстрых решений передай 3).
        """
        try:
            resp = requests.post(
                self.api_url,
                json={"model": self.model, "prompt": prompt, "stream": False},
                timeout=timeout,
            )
            if resp.status_code == 200:
                return resp.json().get("response", "").strip()
        except requests.exceptions.Timeout:
            print(f"⏱️ LLM timeout ({timeout}s)")
        except Exception as e:
            print(f"❌ Ошибка LLM: {e}")
        return ""

    def chat(self, message: str, system_prompt: str | None = None) -> str:
        """Отправляет сообщение в чат с историей диалога."""
        try:
            if system_prompt and not self.conversation_history:
                self.conversation_history.append({"role": "system", "content": system_prompt})

            self.conversation_history.append({"role": "user", "content": message})

            resp = requests.post(
                self.chat_url,
                json={"model": self.model, "messages": self.conversation_history, "stream": False},
                timeout=30,
            )
            if resp.status_code == 200:
                answer = resp.json().get("message", {}).get("content", "").strip()
                self.conversation_history.append({"role": "assistant", "content": answer})
                return answer
        except Exception as e:
            print(f"❌ Ошибка LLM chat: {e}")
        return ""

    def clear_history(self):
        self.conversation_history.clear()
