# app/recommender/search_logic.py

from app.data_loader import load_products, load_categories, get_category_name
from app.model import embed_text
from app.config_loader import load_config
from app.hot_search import record_search_query
from app.logging_config import setup_logger  # ✅ thêm dòng này
import torch
import re

# Setup logger
logger = setup_logger("search_logic")  # ✅ thêm dòng này

# Load config
CONFIG = load_config()

CANDIDATE_K_RATIO = CONFIG["search"]["candidate_k_ratio"]
MIN_MULTIPLIER_TOPK = CONFIG["search"]["min_multiplier_topk"]
BOOST_TITLE_MATCH = CONFIG["search"]["boost_title_match"]
BOOST_DESC_MATCH = CONFIG["search"]["boost_desc_match"]
BOOST_CATEGORY_MATCH = CONFIG["search"]["boost_category_match"]
DYNAMIC_RETRIEVE = CONFIG["search"]["dynamic_retrieve"]

DEBUG_MODE = CONFIG["debug"]["enable_debug_log"]

# Load toàn bộ dữ liệu vào bộ nhớ
PRODUCTS = load_products()
CATEGORIES = load_categories()

# Precompute PRODUCT_EMBEDDINGS khi server start
TITLES = [
    f"Product title: {p['title']}. Description: {p.get('description', '')}"
    for p in PRODUCTS
]
PRODUCT_EMBEDDINGS = embed_text(TITLES)

# ========== Stage 0: Helper Functions ==========

def preprocess_query(query: str):
    """Chuẩn hóa query: lowercase, remove special characters."""
    query = query.lower()
    query = re.sub(r"[^a-z0-9\s]", "", query)
    return query.strip()

# ========== Stage 1: Retrieval ==========

def retrieve_candidates(keyword: str, top_k: int):
    """Dynamic retrieval: semantic retrieval from cached embeddings."""

    keyword_embedding = embed_text([keyword])

    scores = (PRODUCT_EMBEDDINGS @ keyword_embedding.T).squeeze(1)

    num_products = scores.shape[0]

    if DYNAMIC_RETRIEVE:
        candidate_k = min(max(int(CANDIDATE_K_RATIO * num_products), top_k * MIN_MULTIPLIER_TOPK), num_products)
    else:
        candidate_k = min(50, num_products)

    if DEBUG_MODE:
        logger.debug(f"[Retrieve] Total Products: {num_products}, Retrieval K: {candidate_k}")

    top_indices = torch.topk(scores, candidate_k).indices.tolist()

    candidates = []
    for idx in top_indices:
        p = PRODUCTS[idx]
        candidates.append({
            "product": p,
            "semantic_score": scores[idx].item()
        })

    return candidates

# ========== Stage 2: Reranking ==========

def rerank_candidates(candidates, keyword: str):
    """Rerank các candidates dựa trên semantic + lexical + category boost."""

    keyword = preprocess_query(keyword)
    keyword_set = set(keyword.split())

    reranked = []
    for item in candidates:
        p = item["product"]
        semantic_score = item["semantic_score"]

        boost = 0.0
        title = p["title"].lower()
        desc = p.get("description", "").lower()

        for kw in keyword_set:
            if kw in title:
                boost += BOOST_TITLE_MATCH
            elif kw in desc:
                boost += BOOST_DESC_MATCH

        cat_name = get_category_name(p["categoryId"], CATEGORIES).lower()
        if any(kw in cat_name for kw in keyword_set):
            boost += BOOST_CATEGORY_MATCH

        final_score = semantic_score + boost

        reranked.append({
            "product": p,
            "final_score": final_score
        })

    reranked = sorted(reranked, key=lambda x: x["final_score"], reverse=True)

    if DEBUG_MODE:
        logger.debug(f"[Rerank] Final reranked {len(reranked)} items.")

    return reranked

# ========== Stage 3: Search API ==========

def search_products(keyword: str, top_k: int = 5, page: int = 1, page_size: int = 5):
    """Search sản phẩm: Two-Stage Retrieval + Reranking."""

    if DEBUG_MODE:
        logger.info(f"[Search] Incoming Query: '{keyword}' | top_k={top_k} | page={page} | page_size={page_size}")

    # Ghi nhận query vào hot search
    record_search_query(keyword)

    candidates = retrieve_candidates(keyword, top_k)
    reranked = rerank_candidates(candidates, keyword)

    start = (page - 1) * page_size
    end = start + page_size
    selected = reranked[start:end]

    results = []
    for item in selected:
        p = item["product"]
        results.append({
            "id": p["id"],
            "title": p["title"],
            "image_url": p.get("url"),
            "category": get_category_name(p["categoryId"], CATEGORIES),
            "status": p["status"],
            "score": round(item["final_score"], 4)
        })

    return results
