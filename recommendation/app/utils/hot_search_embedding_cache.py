# app/utils/hot_search_embedding_cache.py

import os
import pickle
from typing import Dict, List
from app.model import embed_text
import numpy as np

HOT_SEARCH_EMBEDDING_FILE = "logs/hot_search_embeddings.pkl"

# =========================
# Caching hot search embedding
# =========================

def build_hot_search_embedding(hot_keywords: List[str]) -> Dict[str, np.ndarray]:
    """
    Encode toàn bộ hot keywords thành embedding và lưu vào cache.
    
    Args:
        hot_keywords: list các từ khóa hot search ["leather bag", "wallet", ...]
        
    Returns:
        Dict {keyword: embedding}
    """
    embeddings = embed_text(hot_keywords)

    keyword_to_emb = {}
    for keyword, emb in zip(hot_keywords, embeddings):
        keyword_to_emb[keyword] = emb  # emb dạng np.ndarray

    return keyword_to_emb

def save_embedding_cache(keyword_to_emb: Dict[str, np.ndarray]):
    """
    Save cache embedding hot search ra file.
    """
    os.makedirs("logs", exist_ok=True)
    with open(HOT_SEARCH_EMBEDDING_FILE, "wb") as f:
        pickle.dump(keyword_to_emb, f)

def load_embedding_cache() -> Dict[str, np.ndarray]:
    """
    Load cache embedding từ file.
    """
    if os.path.exists(HOT_SEARCH_EMBEDDING_FILE):
        with open(HOT_SEARCH_EMBEDDING_FILE, "rb") as f:
            cache = pickle.load(f)
        return cache
    return {}
