import unittest
import pandas as pd
from rca_engine.src.memory import MemoryEngine

class TestMemoryEngine(unittest.TestCase):

    def setUp(self):
        self.memory = MemoryEngine()
        data = {
            'cleaned_text': [
                "odu faulty spare needed",
                "site down due to power failure"
            ],
            'RCA': [
                "Hardware Failure - ODU",
                "Power Failure"
            ],
            'Action Plan': [
                "Replace ODU",
                "Reset Power"
            ],
            'Owner': [
                "Field Ops",
                "Power Team"
            ],
            'Status': [
                "Closed",
                "Closed"
            ]
        }
        self.df = pd.DataFrame(data)
        self.memory.train(self.df)

    def test_exact_match(self):
        text = "odu faulty spare needed"
        result = self.memory.find_exact_match(text)
        self.assertIsNotNone(result)
        self.assertEqual(result['RCA'], "Hardware Failure - ODU")

    def test_semantic_match_high_similarity(self):
        text = "odu board is faulty need spare"
        result, score = self.memory.find_semantic_match(text, threshold=0.3) # Low threshold for test
        self.assertIsNotNone(result)
        self.assertEqual(result['RCA'], "Hardware Failure - ODU")
        self.assertGreater(score, 0.3)

    def test_semantic_match_no_match(self):
        text = "completely unrelated issue like software bug"
        result, score = self.memory.find_semantic_match(text, threshold=0.9)
        self.assertIsNone(result)
        self.assertLess(score, 0.9)

if __name__ == '__main__':
    unittest.main()
