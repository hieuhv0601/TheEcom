# app/recommender/rebuild_logic.py

import requests
from app.recommender.recommend_logic import recommend_similar_products
from app.data_loader import load_products
import time

SIMILAR_ITEMS_API = "http://localhost:9999/similarItems"

def rebuild_all_recommendations(top_k=5, delay_per_item=0.05):
    """
    Recommend lại tất cả sản phẩm và gửi từng item lên API similarItems (POST từng cái).
    """
    products = load_products()
    success_count = 0
    fail_count = 0

    for p in products:
        product_id = p['id']
        try:
            recommendations = recommend_similar_products(product_id, top_k=top_k)
            recommend_ids = [item['id'] for item in recommendations]

            record = {
                "id": str(product_id),
                "recommendIds": recommend_ids
            }

            # POST từng sản phẩm 1
            try:
                response = requests.post(SIMILAR_ITEMS_API, json=record)
                response.raise_for_status()
                success_count += 1
            except Exception as e:
                print(f"[Warning] Failed to POST similarItems for {product_id}: {e}")
                fail_count += 1

            time.sleep(delay_per_item)

        except Exception as e:
            print(f"[Error] Recommending {product_id} failed: {e}")
            fail_count += 1

    print(f"[Rebuild] Completed: {success_count} success, {fail_count} fail.")
