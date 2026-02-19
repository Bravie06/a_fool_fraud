from rca_engine.src.preprocessing import Preprocessor
from rca_engine.src.rule_engine import RuleEngine
from rca_engine.src.memory import MemoryEngine
from rca_engine.src.llm_client import LLMClient

class RCAEngine:
    def __init__(self, memory_engine=None):
        self.preprocessor = Preprocessor()
        self.rule_engine = RuleEngine() # Uses default config path
        self.memory_engine = memory_engine if memory_engine else MemoryEngine()
        self.llm_client = LLMClient()

        # Threshold for semantic similarity to be considered "good enough"
        self.semantic_threshold = 0.85

    def process_incident(self, row_data):
        """
        Main pipeline function for a single incident.
        row_data: dict containing 'Concatenated Info', 'Vendor', etc.
        """
        original_text = row_data.get('Concatenated Info', '')
        vendor = row_data.get('Vendor', '')

        # 1. Preprocessing
        processed = self.preprocessor.process_row(original_text)
        cleaned_text = processed['cleaned_text']
        latest_date = processed['latest_date']

        # 2. Rule Engine (Context extraction)
        rules_output = self.rule_engine.apply_rules(cleaned_text, vendor=vendor)

        # Default Output Structure
        result = {
            'RCA': '',
            'Action Plan': '',
            'ETR': latest_date if latest_date else '',
            'Owner': '',
            'Status': 'Open',
            'Confidence': 0.0,
            'Source': 'LLM', # Default
            'Tags': rules_output['tags'],
            'Priority': rules_output['priority']
        }

        # 3. Exact Match
        exact_match = self.memory_engine.find_exact_match(cleaned_text)
        if exact_match:
            result.update(exact_match)
            result['Confidence'] = 1.0
            result['Source'] = 'Exact Match'
            # Check if we should override ETR from history or keep extraction
            # Spec implies extracted date is usually better for current incident
            if latest_date:
                result['ETR'] = latest_date
            return result

        # 4. Semantic Match
        semantic_match, score = self.memory_engine.find_semantic_match(cleaned_text, threshold=self.semantic_threshold)
        if semantic_match:
            result.update(semantic_match)
            result['Confidence'] = float(score) # score is numpy float
            result['Source'] = 'Semantic Match'
            if latest_date:
                result['ETR'] = latest_date
            return result

        # 5. LLM Generation
        # Context for LLM
        context = {
            'priority': rules_output['priority'],
            'category': rules_output.get('category'),
            'tags': rules_output['tags'],
            'vendor': vendor
        }

        llm_response = self.llm_client.generate_solution(cleaned_text, context)

        result['RCA'] = llm_response.get('RCA', '')
        result['Action Plan'] = llm_response.get('Action Plan', '')
        result['Owner'] = llm_response.get('Owner', '')
        result['Status'] = llm_response.get('Status', 'Open')
        result['Confidence'] = llm_response.get('confidence', 0.4)
        result['Source'] = 'LLM'

        if latest_date:
            result['ETR'] = latest_date

        return result
