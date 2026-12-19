import unittest
from unittest.mock import patch


class EvaluationTest(unittest.TestCase):
    def test_requires_real_evidence(self):
        from backend.pipeline import evaluate
        raw = [{"id": "s1", "start": 8, "text": "Nə üçün?"}]
        answers = {
            "5.1": {"score": 3, "reason": "Sual verilir", "evidence_ids": ["s1"]},
            "5.3": {"score": 5, "reason": "Test", "evidence_ids": ["s99"]},
        }
        with patch("backend.pipeline.chat", return_value=answers):
            result = evaluate(raw, [], [], {"syllabus": "", "refs": ""}, {})
        scores = {s["id"]: s for s in result["scores"]}
        self.assertEqual(scores["5.1"]["score"], 3)
        self.assertEqual(scores["5.1"]["evidence"][0]["time"], 8)
        self.assertIsNone(scores["5.3"]["score"])
        self.assertIsNone(scores["3.3"]["score"])
