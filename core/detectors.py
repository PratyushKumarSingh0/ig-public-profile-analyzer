"""Anomaly detection on publicly observed engagement data."""

from typing import Dict, List

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


class AnomalyDetector:
    def detect_engagement_anomalies(self, posts: List[Dict]) -> List[Dict]:
        if len(posts) < 5:
            return []
        data = np.array([
            [int(p.get("likes", 0) or 0), int(p.get("comments", 0) or 0)]
            for p in posts
        ], dtype=float)
        normalized = StandardScaler().fit_transform(data)
        predictions = IsolationForest(contamination=0.1, random_state=42).fit_predict(normalized)
        anomalies = []
        for index, prediction in enumerate(predictions):
            if prediction == -1:
                anomalies.append({
                    "post_index": index,
                    "date": posts[index].get("date"),
                    "likes": posts[index].get("likes", 0),
                    "comments": posts[index].get("comments", 0),
                    "reason": "Unusual engagement pattern",
                    "severity": "medium",
                })
        return anomalies
