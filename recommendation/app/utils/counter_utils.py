# app/utils/counter_utils.py

from collections import Counter
from typing import List

def merge_counters(counters: List[Counter]) -> Counter:
    """
    Gom nhiều Counter lại thành 1 Counter tổng.
    """
    merged = Counter()
    for c in counters:
        merged.update(c)
    return merged

def filter_counter_prefix(counter: Counter, prefix: str) -> Counter:
    """
    Lọc Counter theo prefix (từ khóa bắt đầu bằng prefix).
    """
    prefix = prefix.lower()
    return Counter({kw: cnt for kw, cnt in counter.items() if kw.startswith(prefix)})

def normalize_counter(counter: Counter) -> Counter:
    """
    Chuẩn hóa Counter:
    - Lowercase hết key.
    - Strip space đầu/cuối.
    """
    normalized = Counter()
    for kw, cnt in counter.items():
        kw_norm = kw.lower().strip()
        normalized[kw_norm] += cnt
    return normalized

def top_n(counter: Counter, n: int) -> List[tuple]:
    """
    Lấy top N phần tử xuất hiện nhiều nhất.
    """
    return counter.most_common(n)
