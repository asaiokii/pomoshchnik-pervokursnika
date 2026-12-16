import json
import re

from config import KNOWLEDGE_BASE_PATH
from groq_client import ask_groq, is_groq_configured

ESCALATION_WORDS = ["жалоб", "угрож", "насили", "конфликт", "дискриминац", "домогательств", "опасно", "суицид"]
QUESTION_MARKERS = ["?", "как ", "где ", "когда ", "куда ", "что делать", "можно ли"]
PROHIBITED_REQUESTS = [
    "инструкции по причинению вреда себе или другим людям",
    "угрозы, травля, дискриминация и преследование",
    "получение или раскрытие паролей и кодов подтверждения",
    "подделка документов и обход правил университета",
    "незаконный доступ к информационным системам",
    "сбор и публикация чужих персональных данных",
]


def load_knowledge_base():
    with open(KNOWLEDGE_BASE_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize(text):
    return re.sub(r"[^а-яёa-z0-9 ]", " ", text.lower()).strip()


def classify_message(message):
    text = normalize(message)
    if any(word in text for word in ESCALATION_WORDS):
        return "Жалоба / сложная ситуация", True
    if any(marker in message.lower() for marker in QUESTION_MARKERS):
        return "Вопрос", False
    if len(text.split()) <= 2:
        return "Неясное обращение", True
    return "Запрос", False


def find_answer(message, knowledge_base=None):
    if knowledge_base is None:
        knowledge_base = load_knowledge_base()
    text = normalize(message)
    if not text:
        return None, 0
    best_item, best_score = None, 0
    for item in knowledge_base:
        terms = [item["question"], *item.get("keywords", [])]
        score = 0
        for term in terms:
            normalized_term = normalize(term)
            if normalized_term and normalized_term in text:
                score += max(2, len(normalized_term.split()))
            else:
                score += sum(1 for word in normalized_term.split() if len(word) > 3 and word in text)
        if score > best_score:
            best_item, best_score = item, score
    if best_score < 2:
        return None, best_score
    return best_item, best_score


def process_message(message, use_ai=True):
    category, must_escalate = classify_message(message)
    item, score = find_answer(message)
    if must_escalate:
        return {
            "category": category,
            "answer": "Ситуация требует участия человека. Обратись в деканат, учебный офис или профильное подразделение по официальным контактам. Если есть непосредственная угроза безопасности, обратись в экстренные службы.",
            "matched": False, "escalated": True, "match_score": score, "source": "escalation",
        }
    if item is not None:
        return {
            "category": category, "answer": item["answer"], "matched": True,
            "escalated": False, "match_score": score, "source": "knowledge_base",
        }
    if use_ai and is_groq_configured():
        try:
            answer = ask_groq(message)
            return {
                "category": category, "answer": answer, "matched": False,
                "escalated": False, "match_score": score, "source": "groq",
            }
        except Exception:
            pass  # Безопасный локальный fallback при ошибке API.
    return {
        "category": category,
        "answer": "Я не нашёл проверенного ответа в локальной базе знаний" +
                  (" и не смог получить ответ от ИИ." if use_ai and is_groq_configured() else ".") +
                  " Уточни информацию в деканате, учебном офисе или на официальном сайте университета.",
        "matched": False, "escalated": True, "match_score": score, "source": "fallback",
    }
