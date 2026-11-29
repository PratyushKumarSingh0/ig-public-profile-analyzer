"""Simple linear projections for public engagement data."""

from typing import Dict, List

import numpy as np
from sklearn.linear_model import LinearRegression


class BehaviorPredictor:
    def predict_engagement(self, posts: List[Dict], steps: int = 5) -> Dict:
        if len(posts) < 5:
            return {"status": "Insufficient data"}
        engagement = np.array([
            int(p.get("likes", 0) or 0) + int(p.get("comments", 0) or 0)
            for p in posts
        ])
        x = np.arange(len(engagement)).reshape(-1, 1)
        model = LinearRegression().fit(x, engagement)
        future_x = np.arange(len(engagement), len(engagement) + steps).reshape(-1, 1)
        predictions = model.predict(future_x)
        return {
            "predictions": predictions.tolist(),
            "trend": float(model.coef_[0]),
            "confidence": min(0.85, 0.4 + 0.05 * len(engagement)),
            "next_prediction": float(predictions[0]),
        }
