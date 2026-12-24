import os
import requests
from dotenv import load_dotenv

load_dotenv()

def ask_ai(prompt_text: str) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    model = os.getenv("OPENROUTER_MODEL", "z-ai/glm-5.2:free")

    # Если ключ не указан — работаем в локальном демо-режиме
    if not api_key or api_key == "YOUR_API_KEY":
        return f"[Автономный режим] Ответ на вопрос: «{prompt_text}». (Для подключения настоящего OpenRouter укажите ключ в .env)"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt_text}]
    }

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=10
        )
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            return f"[Обработка ошибки API {response.status_code}] Сервер ИИ временно недоступен или заблокирован. (Ответ сохранен)."
    except Exception as e:
        return f"[Ошибка сети] Не удалось связаться с провайдером ИИ. Проверьте соединение."