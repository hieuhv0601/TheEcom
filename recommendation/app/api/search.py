# app/api/search.py

from fastapi import APIRouter
from app.recommender.search_logic import search_products
from app.schema.recommendation import SearchRequest, SearchResponse

router = APIRouter(prefix="", tags=["Search"])

@router.post("", response_model=SearchResponse)
def search_products_endpoint(request: SearchRequest):
    """
    Search products based on a query string
    """
    results = search_products(request.query, request.top_k)
    return {"results": results}
