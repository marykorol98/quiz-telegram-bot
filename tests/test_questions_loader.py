import os
import tempfile
import unittest

from src.services import QuestionsLoadError, QuestionsLoadErrorCode, load_question_bank


class QuestionsLoaderTests(unittest.TestCase):
    def test_load_question_bank_success(self):
        bank = load_question_bank('data/questions.json')
        self.assertGreaterEqual(len(bank.all_questions), 20)
        self.assertGreaterEqual(len(bank.questions_by_category['movie']), 10)
        self.assertGreaterEqual(len(bank.questions_by_category['music']), 10)

    def test_load_question_bank_invalid_json(self):
        with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', suffix='.json') as tmp:
            tmp.write('{ invalid json')
            path = tmp.name

        try:
            with self.assertRaises(QuestionsLoadError) as exc:
                load_question_bank(path)
            self.assertEqual(exc.exception.code, QuestionsLoadErrorCode.JSON_PARSE_ERROR)
        finally:
            os.unlink(path)


if __name__ == '__main__':
    unittest.main()
