import unittest
import pandas as pd
from rca_engine.src.pipeline import RCAEngine
from rca_engine.src.memory import MemoryEngine

class TestRCAEngine(unittest.TestCase):

    def setUp(self):
        # Create a trained memory engine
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
        df = pd.DataFrame(data)
        self.memory.train(df)

        # Initialize Pipeline
        self.engine = RCAEngine(memory_engine=self.memory)
        # Override rule engine path if necessary, but test uses default which might not exist or use real one
        # The real one exists from step 3. So it should be fine.

    def test_exact_match(self):
        row = {
            'Concatenated Info': "odu faulty spare needed",
            'Vendor': "Huawei"
        }
        result = self.engine.process_incident(row)
        self.assertEqual(result['Source'], 'Exact Match')
        self.assertEqual(result['RCA'], "Hardware Failure - ODU")
        self.assertEqual(result['Confidence'], 1.0)

    def test_semantic_match(self):
        # Use slightly different text but similar enough
        row = {
            'Concatenated Info': "odu board is faulty need spare",
            'Vendor': "Huawei"
        }
        # Force threshold low for test since TF-IDF on small corpus might be tricky
        self.engine.semantic_threshold = 0.1
        result = self.engine.process_incident(row)
        self.assertEqual(result['Source'], 'Semantic Match')
        self.assertEqual(result['RCA'], "Hardware Failure - ODU")
        self.assertLess(result['Confidence'], 1.0)

    def test_llm_generation(self):
        row = {
            'Concatenated Info': "completely new issue unknown cause",
            'Vendor': "Nokia"
        }
        self.engine.semantic_threshold = 0.9 # High threshold to force LLM
        result = self.engine.process_incident(row)
        self.assertEqual(result['Source'], 'LLM')
        self.assertIn("RCA", result)
        self.assertTrue(result['Confidence'] < 0.6)

    def test_rule_application(self):
        row = {
            'Concatenated Info': "site down due to cannibalisation",
            'Vendor': "Nokia"
        }
        result = self.engine.process_incident(row)
        # Check priority
        self.assertEqual(result['Priority'], 'CRITICAL')
        self.assertIn('CANNIBALISATION', result['Tags'])

    def test_date_extraction(self):
        row = {
            'Concatenated Info': "Incident started 01/01/2026. Fixed 05/01/2026.",
            'Vendor': "Nokia"
        }
        result = self.engine.process_incident(row)
        self.assertEqual(result['ETR'], "05/01/2026")

if __name__ == '__main__':
    unittest.main()
