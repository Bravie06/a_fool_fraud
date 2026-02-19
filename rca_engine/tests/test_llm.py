import unittest
from rca_engine.src.llm_client import LLMClient

class TestLLMClient(unittest.TestCase):

    def setUp(self):
        self.client = LLMClient()

    def test_mock_generation_basic(self):
        text = "Site down due to unknown cause."
        result = self.client.generate_solution(text)
        self.assertIn("RCA", result)
        self.assertIn("Action Plan", result)
        self.assertIn("Owner", result)
        self.assertIn("Status", result)
        self.assertGreater(result['confidence'], 0.0)

    def test_mock_generation_with_context(self):
        text = "Waiting for spare part."
        context = {"category": "LOGISTICS"}
        result = self.client.generate_solution(text, context)
        self.assertEqual(result['RCA'], "Material unavailability")
        self.assertEqual(result['Owner'], "Logistics")
        self.assertGreaterEqual(result['confidence'], 0.6)

    def test_mock_generation_keyword(self):
        text = "ODU board failure."
        result = self.client.generate_solution(text)
        self.assertEqual(result['RCA'], "Potential ODU Fault")
        self.assertEqual(result['Owner'], "Field Ops")

if __name__ == '__main__':
    unittest.main()
