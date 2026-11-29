"""Lightweight aggregate sentiment analysis."""

from typing import Dict, List

import numpy as np
from textblob import TextBlob


class SentimentAnalyzer:
    def analyze(self, text: str) -> Dict:
        if not text:
            return {"polarity": 0.0, "subjectivity": 0.0, "label": "Neutral", "confidence": 0.0}
        sentiment = TextBlob(text).sentiment
        polarity = float(sentiment.polarity)
        return {
            "polarity": polarity,
            "subjectivity": float(sentiment.subjectivity),
            "label": "Positive" if polarity > 0.1 else "Negative" if polarity < -0.1 else "Neutral",
            "confidence": 0.6,
        }

    def analyze_batch(self, texts: List[str]) -> List[Dict]:
        return [self.analyze(text) for text in texts]
