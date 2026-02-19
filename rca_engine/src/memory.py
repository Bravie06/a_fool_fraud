import hashlib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class MemoryEngine:
    def __init__(self):
        self.exact_memory = {}
        self.vectorizer = None
        self.tfidf_matrix = None
        self.history_df = None
        self.texts = []

    def _compute_hash(self, text):
        return hashlib.md5(text.encode('utf-8')).hexdigest()

    def train(self, df):
        """
        Trains the memory engine with historical data.
        df: DataFrame containing 'cleaned_text', 'RCA', 'Action Plan', etc.
        """
        # Filter rows with valid RCA (assuming RCA presence means validated case)
        valid_df = df[df['RCA'].notna() & (df['RCA'] != '')].copy()

        self.history_df = valid_df.reset_index(drop=True)
        self.texts = self.history_df['cleaned_text'].tolist()

        # Build Exact Match Memory
        self.exact_memory = {}
        for idx, row in self.history_df.iterrows():
            text_hash = self._compute_hash(row['cleaned_text'])
            solution = {
                'RCA': row['RCA'],
                'Action Plan': row['Action Plan'],
                'Owner': row['Owner'],
                'Status': row['Status']
                # ETR is dynamic, usually from current text, but we store history's ETR just in case?
                # The prompt says "ETR (date finale à restituer)" or "based on date extraction".
                # For exact match, we might want to reuse the logic or the pattern, but the specific date changes.
                # However, the user said: "reutilise... le meme ETR". But ETR is a date.
                # If I reuse the date from 2025 for a 2026 case, it's wrong.
                # The user clarification: "ETR (dernière date extraite automatiquement)".
                # So the memory shouldn't override the extracted date unless it's a fixed duration logic.
                # I'll store it but the pipeline will likely prioritize extraction.
            }
            self.exact_memory[text_hash] = solution

        # Build Semantic Match Memory (TF-IDF)
        if self.texts:
            self.vectorizer = TfidfVectorizer()
            self.tfidf_matrix = self.vectorizer.fit_transform(self.texts)

    def find_exact_match(self, text):
        text_hash = self._compute_hash(text)
        return self.exact_memory.get(text_hash)

    def find_semantic_match(self, text, threshold=0.7):
        if not self.vectorizer or self.tfidf_matrix is None:
            return None, 0.0

        query_vec = self.vectorizer.transform([text])
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()

        if not similarities.size > 0:
            return None, 0.0

        best_idx = np.argmax(similarities)
        best_score = similarities[best_idx]

        if best_score >= threshold:
            solution = self.history_df.iloc[best_idx].to_dict()
            # Return specific fields
            return {
                'RCA': solution['RCA'],
                'Action Plan': solution['Action Plan'],
                'Owner': solution['Owner'],
                'Status': solution['Status']
            }, best_score

        return None, best_score
