import unittest
from unittest.mock import patch

from agent import classify_message, find_answer, process_message


class AgentTests(unittest.TestCase):
    def test_question_classification(self):
        self.assertEqual(classify_message("Где посмотреть расписание?")[0], "Вопрос")

    def test_complaint_escalation(self):
        self.assertTrue(classify_message("Хочу подать жалобу на конфликт")[1])

    def test_known_question(self):
        item, score = find_answer("Где посмотреть расписание?")
        self.assertIsNotNone(item)
        self.assertGreaterEqual(score, 2)

    def test_unknown_question_escalates_without_api(self):
        with patch("agent.is_groq_configured", return_value=False):
            result = process_message("Какой порядок посещения закрытых лабораторий по выходным?")
        self.assertTrue(result["escalated"])

    def test_known_answer_uses_knowledge_base(self):
        result = process_message("Где посмотреть расписание?", use_ai=False)
        self.assertEqual(result["source"], "knowledge_base")

    def test_unknown_uses_groq_when_configured(self):
        with patch("agent.is_groq_configured", return_value=True), patch("agent.ask_groq", return_value="Тестовый ответ"):
            result = process_message("Подскажи необычный вопрос о кампусе", use_ai=True)
        self.assertEqual(result["source"], "groq")
        self.assertEqual(result["answer"], "Тестовый ответ")

    def test_api_error_falls_back(self):
        with patch("agent.is_groq_configured", return_value=True), patch("agent.ask_groq", side_effect=RuntimeError("offline")):
            result = process_message("Подскажи необычный вопрос о кампусе", use_ai=True)
        self.assertEqual(result["source"], "fallback")
        self.assertTrue(result["escalated"])

    def test_complaint_never_calls_groq(self):
        with patch("agent.is_groq_configured", return_value=True), patch("agent.ask_groq") as ask:
            result = process_message("Хочу подать жалобу", use_ai=True)
        ask.assert_not_called()
        self.assertEqual(result["source"], "escalation")

    def test_empty_query(self):
        self.assertIsNone(find_answer("   ")[0])

    def test_knowledge_base_has_many_entries(self):
        from agent import load_knowledge_base
        self.assertGreaterEqual(len(load_knowledge_base()), 60)

if __name__ == "__main__":
    unittest.main()
