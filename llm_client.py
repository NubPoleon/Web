import httpx

MODEL_NAME = "qwen2.5-0.5b-instruct"  # Можно оставить или указать свою модель
LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"
ASSISTANT_PROMPT = "Ты — полезный ассистент, который отвечает на вопросы пользователя, учитывая контекст диалога."

async def generate_reply(history: list[dict], user_query: str) -> str:
    """
    Генерирует ответ, используя историю диалога и текущий запрос.
    """
    
    full_context = [
        {"role": "system", "content": ASSISTANT_PROMPT},
        *history,
        {"role": "user", "content": user_query}
    ]
    
    payload = {
        "model": MODEL_NAME,
        "messages": full_context,
        "temperature": 0.7,
        "max_tokens": 4086,
        "stream": False,
    }
    
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(LM_STUDIO_URL, json=payload)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]