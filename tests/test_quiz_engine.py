import unittest

from src.services import QuizEngine, load_question_bank


class QuizEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = load_question_bank('data/questions.json')
        cls.engine = QuizEngine(cls.bank)

    def test_select_questions_by_category(self):
        selected = self.engine.select_questions('movie', count=5)
        self.assertEqual(len(selected), 5)
        self.assertTrue(all(q.category == 'movie' for q in selected))

    def test_evaluate_answer(self):
        question = self.bank.questions_by_category['music'][0]
        is_correct, correct_option = self.engine.evaluate_answer(question, question.correct_index)
        self.assertTrue(is_correct)
        self.assertEqual(correct_option, question.options[question.correct_index])

    def test_format_question_text(self):
        question = self.bank.questions_by_category['movie'][0]
        text = self.engine.format_question_text(question, index=1, total=5)
        self.assertIn('Вопрос 1/5 (Кино)', text)
        self.assertIn(question.question, text)


if __name__ == '__main__':
    unittest.main()
