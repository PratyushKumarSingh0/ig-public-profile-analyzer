"""Basic post pattern recognition."""

from collections import Counter
from datetime import datetime
from typing import Dict, List

import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


class PatternRecognizer:
    def cluster_posts(self, posts: List[Dict], n_clusters: int = 3) -> Dict:
        if len(posts) < n_clusters:
            return {"status": "Insufficient data"}
        features = np.array([
            [int(p.get("likes", 0) or 0), int(p.get("comments", 0) or 0)]
            for p in posts
        ], dtype=float)
        features = StandardScaler().fit_transform(features)
        labels = KMeans(n_clusters=n_clusters, random_state=42, n_init=10).fit_predict(features)
        clusters = {}
        for index in range(n_clusters):
            selected = [posts[i] for i, label in enumerate(labels) if label == index]
            if selected:
                clusters[f"cluster_{index}"] = {
                    "size": len(selected),
                    "avg_likes": float(np.mean([p.get("likes", 0) for p in selected])),
                    "avg_comments": float(np.mean([p.get("comments", 0) for p in selected])),
                }
        return {"clusters": clusters, "total_posts": len(posts)}

    def find_temporal_patterns(self, posts: List[Dict]) -> Dict:
        dates = []
        for post in posts:
            try:
                dates.append(datetime.fromisoformat(post["date"].replace("Z", "+00:00")))
            except (KeyError, TypeError, ValueError):
                continue
        intervals = [
            (dates[i] - dates[i - 1]).total_seconds() / 3600
            for i in range(1, len(dates))
        ]
        if not intervals:
            return {"status": "No intervals calculated"}
        return {
            "avg_interval_hours": float(np.mean(intervals)),
            "min_interval_hours": float(min(intervals)),
            "max_interval_hours": float(max(intervals)),
            "consistency": float(1 - min(1, np.std(intervals) / max(1, np.mean(intervals)))),
        }
