# app/cache/book_cache.py
from .redis_config import get_cache, set_cache, invalidate_cache_by_pattern
from typing import Optional, Dict, Any

LIST_KEY = "book_:list"      # key para listado
DETAIL_KEY_PREFIX = "book_:detail:"  # detalle por id

def cache_book_list(key_suffix: str = ""):
    return f"{LIST_KEY}{key_suffix}"

def cache_book_detail(book_id: int):
    return f"{DETAIL_KEY_PREFIX}{book_id}"

def get_cached_list(key_suffix: str = "") -> Optional[Dict[str, Any]]:
    return get_cache(cache_book_list(key_suffix))

def set_cached_list(value: Any, ttl: int = 300, key_suffix: str = ""):
    set_cache(cache_book_list(key_suffix), value, ttl)

def get_cached_detail(book_id: int) -> Optional[Dict[str, Any]]:
    return get_cache(cache_book_detail(book_id))

def set_cached_detail(book_id: int, value: Any, ttl: int = 300):
    set_cache(cache_book_detail(book_id), value, ttl)

def invalidate_book_caches():
    # invalidar listado y detalles
    invalidate_cache_by_pattern("book_*")
