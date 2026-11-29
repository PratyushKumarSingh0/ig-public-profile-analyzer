from core.analyzers import ContentAnalyzer


def test_empty_posts():
    assert ContentAnalyzer().analyze_posts([]) == {"status": "No public posts found"}


def test_basic_analysis():
    posts = [
        {"date": "2025-01-01T12:00:00+00:00", "likes": 100, "comments": 10,
         "caption": "Hello #python", "is_video": False},
        {"date": "2025-01-02T12:00:00+00:00", "likes": 200, "comments": 20,
         "caption": "More #python #ai", "is_video": True},
    ]
    result = ContentAnalyzer().analyze_posts(posts)
    assert result["engagement_analysis"]["avg_likes"] == 150
    assert result["hashtag_analysis"]["unique_hashtags"] == 2
