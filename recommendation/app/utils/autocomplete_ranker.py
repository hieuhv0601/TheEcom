# app/utils/autocomplete_ranker.py

from typing import List, Dict
from app.utils.hot_search_embedding_cache import load_embedding_cache
from app.model import embed_text
import torch

# Load cache sẵn khi server start
embedding_cache = load_embedding_cache()

def compute_semantic_similarity_from_cache(input_text: str, keyword: str) -> float:
    """
    Tính semantic similarity bằng cache embedding của keyword + encode input mới.
    """

    if keyword not in embedding_cache:
        return 0.0

    input_emb = embed_text([input_text])  # (1, dim)
    keyword_emb = embedding_cache[keyword]  # (dim,)

    input_emb = torch.tensor(input_emb)
    keyword_emb = torch.tensor(keyword_emb)

    # Normalize (nếu model của bạn chưa normalize sẵn)
    input_emb = torch.nn.functional.normalize(input_emb, p=2, dim=1)
    keyword_emb = torch.nn.functional.normalize(keyword_emb, p=2, dim=0)

    similarity = torch.matmul(input_emb, keyword_emb).item()
    return similarity

def normalize_hotness(count: int, min_count: int, max_count: int) -> float:
    if max_count == min_count:
        return 1.0
    return (count - min_count) / (max_count - min_count)

def compute_matching_bonus(input_text: str, keyword: str) -> float:
    input_text = input_text.lower()
    keyword = keyword.lower()
    if keyword.startswith(input_text):
        return 0.2
    elif input_text in keyword:
        return 0.05
    else:
        return 0.0

def rank_candidates(
    input_text: str,
    candidates: List[Dict],
    alpha: float = 0.7,
    beta: float = 0.3,
    top_n: int = 5
) -> List[Dict]:
    if not candidates:
        return []

    counts = [c["count"] for c in candidates]
    min_count = min(counts)
    max_count = max(counts)

    ranked = []

    for c in candidates:
        sem_score = compute_semantic_similarity_from_cache(input_text, c["keyword"])
        hot_score = normalize_hotness(c["count"], min_count, max_count)
        matching_bonus = compute_matching_bonus(input_text, c["keyword"])

        final_score = alpha * sem_score + beta * hot_score + matching_bonus

        ranked.append({
            "keyword": c["keyword"],
            "count": c["count"],
            "final_score": round(final_score, 4)
        })

    ranked = sorted(ranked, key=lambda x: x["final_score"], reverse=True)

    return ranked[:top_n]
