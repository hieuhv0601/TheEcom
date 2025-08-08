from fastapi import APIRouter, Query
from app.hot_search import get_top_hot_search
from app.utils.autocomplete_ranker import rank_candidates

router = APIRouter(tags=["HotSearch"])

@router.get("")
def hot_search(
    top_n: int = Query(10, description="Số lượng từ khóa muốn lấy"),
    scope: str = Query("all", description="Scope: all / today / this_week"),
    prefix: str = Query(None, description="Prefix để lọc và xếp hạng (gợi ý autocomplete)")
):
    """
    API trả về danh sách từ khóa tìm kiếm phổ biến nhất:
    - Nếu có prefix thì dùng rank_candidates để xếp hạng theo độ gần input + độ hot.
    """

    # Bước 1: Lấy thô các từ khóa hot
    raw_hot_keywords = get_top_hot_search(top_n=100, scope=scope)

    candidates = [{"keyword": kw, "count": cnt} for kw, cnt in raw_hot_keywords]

    # Bước 2: Nếu có prefix, thì apply ranking thông minh
    if prefix:
        candidates = [c for c in candidates if c["keyword"].startswith(prefix.lower())]
        candidates = rank_candidates(prefix, candidates, alpha=0.7, beta=0.3, top_n=top_n)
    else:
        candidates = candidates[:top_n]

    # Bước 3: Trả kết quả
    return {
        "hot_search": [{"keyword": c["keyword"], "count": c["count"]} for c in candidates]
    }
