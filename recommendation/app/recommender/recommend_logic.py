# app/recommender/recommend_logic.py

from typing import List
import torch
from app.model import embed_text
from app.data_loader import load_products, load_categories, load_ratings, load_cart, get_category_name
from app.recommender.scoring import compute_boost

# Khai báo cache biến toàn cục, nhưng **chưa khởi tạo**
PRODUCTS = []
CATEGORIES = []
RATINGS = []
CART = []
PRODUCT_EMBEDDINGS = None

def init_data():
    global PRODUCTS, CATEGORIES, RATINGS, CART, PRODUCT_EMBEDDINGS

    if PRODUCTS:  # nếu đã init rồi thì không init lại
        return

    print("Loading products, categories, ratings, cart...")
    PRODUCTS = load_products()
    CATEGORIES = load_categories()
    RATINGS = load_ratings()
    CART = load_cart()

    print("Embedding all products...")
    titles = [
        f"Product title: {p['title']}. Description: {p['description']}. Category: {get_category_name(p['categoryId'], CATEGORIES)}."
        for p in PRODUCTS
    ]
    PRODUCT_EMBEDDINGS = embed_text(titles)
    print("Embedding completed!")

def recommend_similar_products(product_id: str, user_id: str = None, top_k: int = 5):
    """Recommend top_k similar products for a given product_id."""

    if not PRODUCTS:
        init_data()

    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not product:
        raise ValueError("Product not found.")

    query_text = f"Product title: {product['title']}. Description: {product['description']}. Category: {get_category_name(product['categoryId'], CATEGORIES)}."
    query_embedding = embed_text([query_text])

    scores = (PRODUCT_EMBEDDINGS @ query_embedding.T).squeeze(1)
    if user_id:
        boosts = torch.tensor([
            compute_boost(p, user_id, RATINGS, CART, CATEGORIES)
            for p in PRODUCTS
        ])
        boosts = boosts.to(scores.device)  # ⚡ fix device mismatch
        final_scores = scores + boosts
    else:
        final_scores = scores


    top_indices = torch.topk(final_scores, top_k).indices.tolist()

    results = []
    for idx in top_indices:
        p = PRODUCTS[idx]
        results.append({
            "id": p["id"],
            "title": p["title"],
            "image_url": p.get("url"),
            "category": get_category_name(p["categoryId"], CATEGORIES),
            "status": p["status"],
            "score": round(final_scores[idx].item(), 4)
        })

    return results
