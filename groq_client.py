"""Интеграция с Groq через OpenAI-совместимый Chat Completions API."""
import os

BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODEL = "openai/gpt-oss-20b"


def is_groq_configured() -> bool:
    return bool(os.getenv("GROQ_API_KEY", "").strip())


def ask_groq(message: str) -> str:
    """Возвращает ответ модели. Исключения обрабатываются вызывающим кодом."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Не задан GROQ_API_KEY")

    from openai import OpenAI

    client = OpenAI(
        api_key=api_key,
        base_url=BASE_URL,
        timeout=30.0,
        max_retries=1,
    )
    completion = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", DEFAULT_MODEL),
        messages=[
            {
                "role": "system",
                "content": (
                    "Ты — помощник первокурсника университета. Отвечай по-русски, "
                    "доброжелательно, конкретно и кратко. Не выдумывай правила, "
                    "сроки, контакты и документы конкретного вуза. Если точных "
                    "данных нет, прямо скажи об этом и посоветуй уточнить их "
                    "в учебном офисе или на официальном сайте. Не проси пароли, "
                    "коды подтверждения и другие секретные данные. Не выдавай "
                    "себя за сотрудника университета."
                ),
            },
            {"role": "user", "content": message},
        ],
        temperature=0.3,
        max_tokens=700,
    )
    answer = completion.choices[0].message.content
    if not answer or not answer.strip():
        raise RuntimeError("Groq вернул пустой ответ")
    return answer.strip()
