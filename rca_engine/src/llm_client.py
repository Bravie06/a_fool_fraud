import random

class LLMClient:
    def __init__(self, model_name="mock"):
        self.model_name = model_name

    def generate_solution(self, text, context=None):
        """
        Generates a solution using an LLM.
        text: The cleaned text description of the incident.
        context: Optional dictionary with rule-based hints (priority, category).

        Returns:
            dict: {
                'RCA': str,
                'Action Plan': str,
                'Owner': str,
                'Status': str,
                'confidence': float
            }
        """
        if self.model_name == "mock":
            return self._mock_generation(text, context)
        else:
            # Placeholder for real LLM integration (e.g., OpenAI, LlamaCPP)
            raise NotImplementedError(f"Model {self.model_name} not implemented.")

    def _mock_generation(self, text, context):
        # enhance mock with some heuristic logic based on keywords
        rca = "Undetermined - Requires manual analysis"
        action = "Investigate site logs and alarm history."
        owner = "NOC Front Office"
        status = "Open"
        confidence = 0.4

        if context:
            if context.get('category') == 'LOGISTICS':
                rca = "Material unavailability"
                action = "Follow up on spare part delivery."
                owner = "Logistics"
                confidence = 0.6
            elif context.get('priority') == 'CRITICAL':
                rca = "Critical Failure"
                action = "Immediate intervention required."
                owner = "Field Operations"
                confidence = 0.5

        # Very basic keyword detection for mock purposes
        if "odu" in text.lower():
            rca = "Potential ODU Fault"
            action = "Check ODU status and cabling."
            owner = "Field Ops"
            confidence = 0.5
        elif "power" in text.lower():
            rca = "Power Supply Issue"
            action = "Check rectifier and batteries."
            owner = "Energy Team"
            confidence = 0.5

        return {
            'RCA': rca,
            'Action Plan': action,
            'Owner': owner,
            'Status': status,
            'confidence': confidence
        }
