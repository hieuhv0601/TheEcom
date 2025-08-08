# app/api/recommend.py

from fastapi import APIRouter, HTTPException, Query
from app.recommender.recommend_logic import recommend_similar_products
from app.recommender.rebuild_logic import rebuild_all_recommendations
from app.schema.recommendation import RecommendResponse
import requests

router = APIRouter(prefix="", tags=["Recommendation"])

@router.get("/{product_id}", response_model=RecommendResponse)
def get_recommendations(product_id: str, user_id: str = None, top_k: int = 5):
    """
    Recommend similar products for a given product_id, optional by user_id.
    Also push mapping to /similarItems.
    """
    try:
        recommendations = recommend_similar_products(product_id, user_id=user_id, top_k=top_k)

        similar_ids = [str(item['id']) for item in recommendations]
        mapping_data = {
            "id": str(product_id),
            "recommendIds": similar_ids
        }

        try:
            response = requests.post("http://localhost:9999/similarItems", json=mapping_data)
            response.raise_for_status()
        except Exception as e:
            print(f"[Warning] Failed to POST to similarItems: {e}")

        return {"recommended": recommendations}

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/rebuild")
def rebuild_recommendations():
    """
    API to manually trigger rebuilding all product recommendations and batch push to /similarItems.
    """
    try:
        rebuild_all_recommendations(top_k=5)
        return {"message": "Rebuild successfully triggered"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Rebuild failed: {str(e)}")
