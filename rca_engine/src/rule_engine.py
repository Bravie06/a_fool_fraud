import yaml
import re

class RuleEngine:
    def __init__(self, config_path="rca_engine/config/rules.yaml"):
        self.config_path = config_path
        self.rules = self._load_rules()

    def _load_rules(self):
        try:
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading rules: {e}")
            return {}

    def apply_rules(self, text, vendor=None):
        results = {
            "priority": "NORMAL",
            "tags": [],
            "category": None,
            "rca_hint": None,
            "action_hint": None
        }

        rules_root = self.rules.get('rules', {})

        # Check critical keywords
        critical_rules = rules_root.get('critical_keywords', [])
        for rule in critical_rules:
            if re.search(rule['pattern'], text, re.IGNORECASE):
                # Update priority if the new rule is higher
                current_prio = results["priority"]
                new_prio = rule.get('priority', 'NORMAL')
                if new_prio == "CRITICAL" or (new_prio == "HIGH" and current_prio == "NORMAL"):
                    results["priority"] = new_prio

                if rule.get('tag'):
                    results["tags"].append(rule['tag'])
                if rule.get('action_hint'):
                    results["action_hint"] = rule['action_hint']

        # Check classification rules
        classification_rules = rules_root.get('classification_rules', [])
        for rule in classification_rules:
            if re.search(rule['pattern'], text, re.IGNORECASE):
                results["category"] = rule.get('category')
                if rule.get('rca_hint'):
                    results["rca_hint"] = rule['rca_hint']

        # Check vendor specific rules
        if vendor:
            vendor_rules = rules_root.get('vendor_specific', {}).get(vendor, [])
            for rule in vendor_rules:
                if re.search(rule['pattern'], text, re.IGNORECASE):
                    if rule.get('component'):
                        results["tags"].append(f"Component: {rule['component']}")

        return results
