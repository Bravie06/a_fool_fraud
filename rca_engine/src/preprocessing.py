import re
from datetime import datetime
import pandas as pd

class Preprocessor:
    def __init__(self):
        # Regex for DD/MM/YYYY or YYYY-MM-DD
        self.date_pattern = re.compile(r'(\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2})')

    def clean_text(self, text):
        if not isinstance(text, str):
            return ""
        # Remove multiple spaces, newlines
        cleaned = re.sub(r'\s+', ' ', text).strip()
        # Convert to lowercase for processing, but keep original for display if needed?
        # The prompt says "clean text", usually implies normalization.
        return cleaned.lower()

    def extract_dates(self, text):
        """Returns a list of datetime objects found in the text."""
        matches = self.date_pattern.findall(text)
        dates = []
        for match in matches:
            try:
                # Try DD/MM/YYYY
                dt = datetime.strptime(match, '%d/%m/%Y')
                dates.append(dt)
            except ValueError:
                try:
                    # Try YYYY-MM-DD
                    dt = datetime.strptime(match, '%Y-%m-%d')
                    dates.append(dt)
                except ValueError:
                    continue
        return sorted(dates)

    def get_latest_date(self, text):
        """Returns the latest date found as a string, or None."""
        dates = self.extract_dates(text)
        if dates:
            return dates[-1].strftime('%d/%m/%Y')
        return None

    def process_row(self, row_text):
        """Main processing function for a single text entry."""
        cleaned = self.clean_text(row_text)
        latest_date = self.get_latest_date(row_text) # Extract from original or cleaned? cleaned is fine.
        return {
            'cleaned_text': cleaned,
            'latest_date': latest_date
        }
