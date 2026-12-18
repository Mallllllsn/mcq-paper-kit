import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import mcq_paper


SAMPLE = [
    {"n": 1, "topic": "Geography", "question": "Longest river in India?",
     "options": ["Yamuna", "Ganga", "Godavari"], "answer": 1},
    {"n": 2, "question": "Symbol for water?",
     "options": ["CO2", "H2O"], "answer": "B"},
]


class McqPaperTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.qpath = os.path.join(self.dir, "questions.json")
        with open(self.qpath, "w", encoding="utf-8") as f:
            json.dump(SAMPLE, f)
        self.questions = mcq_paper.load_questions(self.qpath)

    def test_fetch_shows_question_without_answer(self):
        text = mcq_paper.fetch(self.questions, 1)
        self.assertIn("Longest river in India?", text)
        self.assertIn("B. Ganga", text)

    def test_fetch_missing_question_raises(self):
        with self.assertRaises(ValueError):
            mcq_paper.fetch(self.questions, 99)

    def test_score_counts_correct_wrong_skipped(self):
        correct, wrong, skipped = mcq_paper.score(self.questions, {1: 1, 2: 0})
        self.assertEqual(correct, [1])
        self.assertEqual(wrong, [2])
        self.assertEqual(skipped, [])
        correct, wrong, skipped = mcq_paper.score(self.questions, {1: None})
        self.assertEqual(skipped, [1, 2])

    def test_letter_and_index_answers_both_work(self):
        self.assertEqual(mcq_paper.answer_index(SAMPLE[0]), 1)
        self.assertEqual(mcq_paper.answer_index(SAMPLE[1]), 1)

    def test_duplicate_numbers_rejected(self):
        bad = os.path.join(self.dir, "bad.json")
        with open(bad, "w", encoding="utf-8") as f:
            json.dump([SAMPLE[0], SAMPLE[0]], f)
        with self.assertRaises(ValueError):
            mcq_paper.load_questions(bad)

    def test_wrong_report_names_correct_option(self):
        report = mcq_paper.wrong_report(self.questions, {1: 0, 2: 1})
        self.assertIn("correct:", report)
        self.assertIn("Ganga", report)


if __name__ == "__main__":
    unittest.main()
