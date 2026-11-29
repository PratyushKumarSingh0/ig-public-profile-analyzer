"""Stateless content analysis."""

import re
from collections import Counter
from datetime import datetime
from typing import Dict, List

import numpy as np
from textblob import TextBlob


class ContentAnalyzer:
    def analyze_posts(self, posts: List[Dict]) -> Dict:
        if not posts:
            return {"status": "No public posts found"}
        return {
            "caption_analysis": self.analyze_captions(posts),
            "hashtag_analysis": self.analyze_hashtags(posts),
            "media_analysis": self.analyze_media(posts),
            "engagement_analysis": self.analyze_engagement(posts),
            "temporal_analysis": self.analyze_temporal(posts),
            "sentiment_analysis": self.analyze_sentiment(posts),
        }

    def analyze_captions(self, posts: List[Dict]) -> Dict:
        captions = [p.get("caption", "") for p in posts if p.get("caption")]
        lengths = [len(c) for c in captions]
        return {
            "avg_length": float(np.mean(lengths)) if lengths else 0,
            "max_length": max(lengths) if lengths else 0,
            "min_length": min(lengths) if lengths else 0,
            "total_words": sum(len(c.split()) for c in captions),
            "unique_words": len(set(" ".join(captions).split())),
        }

    def analyze_hashtags(self, posts: List[Dict]) -> Dict:
        hashtags = []
        for post in posts:
            hashtags.extend(re.findall(r"#([A-Za-z0-9_]+)", post.get("caption", "")))
        counter = Counter(hashtags)
        return {
            "total_hashtags": len(hashtags),
            "unique_hashtags": len(counter),
            "top_hashtags": counter.most_common(10),
            "avg_per_post": len(hashtags) / len(posts) if posts else 0,
            "hashtag_diversity": len(counter) / len(hashtags) if hashtags else 0,
        }

    def analyze_media(self, posts: List[Dict]) -> Dict:
        videos = sum(1 for p in posts if p.get("is_video", False))
        photos = len(posts) - videos
        return {
            "total_posts": len(posts),
            "videos": videos,
            "photos": photos,
            "video_percentage": videos / len(posts) * 100 if posts else 0,
            "photo_percentage": photos / len(posts) * 100 if posts else 0,
        }

    def analyze_engagement(self, posts: List[Dict]) -> Dict:
        likes = [int(p.get("likes", 0) or 0) for p in posts]
        comments = [int(p.get("comments", 0) or 0) for p in posts]
        return {
            "avg_likes": float(np.mean(likes)) if likes else 0,
            "avg_comments": float(np.mean(comments)) if comments else 0,
            "total_likes": sum(likes),
            "total_comments": sum(comments),
            "max_likes": max(likes) if likes else 0,
            "max_comments": max(comments) if comments else 0,
        }

    def analyze_temporal(self, posts: List[Dict]) -> Dict:
        dates = []
        for post in posts:
            try:
                dates.append(datetime.fromisoformat(post["date"].replace("Z", "+00:00")))
            except (KeyError, TypeError, ValueError):
                continue
        if not dates:
            return {"status": "No date data"}
        hours = [d.hour for d in dates]
        weekdays = [d.strftime("%A") for d in dates]
        span_days = (max(dates) - min(dates)).days + 1
        return {
            "most_active_hour": Counter(hours).most_common(1)[0][0],
            "most_active_day": Counter(weekdays).most_common(1)[0][0],
            "posting_frequency": len(dates) / span_days,
            "hour_distribution": dict(Counter(hours)),
            "day_distribution": dict(Counter(weekdays)),
        }

    def analyze_sentiment(self, posts: List[Dict]) -> Dict:
        captions = [p.get("caption", "") for p in posts if p.get("caption")]
        if not captions:
            return {"status": "No captions for sentiment analysis"}
        polarities = [float(TextBlob(c).sentiment.polarity) for c in captions]
        subjectivities = [float(TextBlob(c).sentiment.subjectivity) for c in captions]
        average = float(np.mean(polarities))
        return {
            "average_polarity": average,
            "average_subjectivity": float(np.mean(subjectivities)),
            "sentiment_label": "Positive" if average > 0.1 else "Negative" if average < -0.1 else "Neutral",
            "polarity_distribution": {
                "positive": sum(v > 0.1 for v in polarities),
                "neutral": sum(-0.1 <= v <= 0.1 for v in polarities),
                "negative": sum(v < -0.1 for v in polarities),
            },
        }
