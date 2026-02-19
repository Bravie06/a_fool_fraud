import unittest
import os
import yaml
from rca_engine.src.rule_engine import RuleEngine

class TestRuleEngine(unittest.TestCase):

    def setUp(self):
        # Create a temporary rules file for testing
        self.test_rules_path = "test_rules.yaml"
        rules_content = {
            "rules": {
                "critical_keywords": [
                    {
                        "pattern": "cannibalisation",
                        "priority": "CRITICAL",
                        "tag": "CANNIBALISATION",
                        "action_hint": "Check specific site"
                    }
                ],
                "classification_rules": [
                    {
                        "pattern": "spare.*ETD",
                        "category": "LOGISTICS",
                        "rca_hint": "Spare pending"
                    }
                ],
                "vendor_specific": {
                    "Huawei": [
                        {
                            "pattern": "ODU.*faulty",
                            "component": "ODU"
                        }
                    ]
                }
            }
        }
        with open(self.test_rules_path, "w") as f:
            yaml.dump(rules_content, f)

        self.engine = RuleEngine(self.test_rules_path)

    def tearDown(self):
        if os.path.exists(self.test_rules_path):
            os.remove(self.test_rules_path)

    def test_critical_rule(self):
        text = "Site is down due to cannibalisation of power module."
        result = self.engine.apply_rules(text)
        self.assertEqual(result['priority'], "CRITICAL")
        self.assertIn("CANNIBALISATION", result['tags'])

    def test_classification_rule(self):
        text = "Waiting for spare part. ETD is tomorrow."
        result = self.engine.apply_rules(text)
        self.assertEqual(result['category'], "LOGISTICS")
        self.assertEqual(result['rca_hint'], "Spare pending")

    def test_vendor_rule(self):
        text = "ODU board faulty."
        result = self.engine.apply_rules(text, vendor="Huawei")
        self.assertIn("Component: ODU", result['tags'])

    def test_no_match(self):
        text = "Just a regular incident."
        result = self.engine.apply_rules(text)
        self.assertEqual(result['priority'], "NORMAL")
        self.assertEqual(result['category'], None)

if __name__ == '__main__':
    unittest.main()
