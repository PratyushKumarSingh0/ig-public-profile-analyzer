from utils.cache import CacheManager


def test_cache_round_trip(tmp_path):
    cache = CacheManager(str(tmp_path))
    assert cache.set("example", {"count": 3})
    assert cache.get("example", max_age=60) == {"count": 3}
