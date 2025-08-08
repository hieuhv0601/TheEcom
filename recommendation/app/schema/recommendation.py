# app/schema/recommendation.py

from typing import List, Optional
from pydantic import BaseModel

# ==== Đã có sẵn ====
class RecommendItem(BaseModel):
    id: str
    title: str
    image_url: Optional[str]
    category: Optional[str]
    status: Optional[str]
    score: float

class RecommendResponse(BaseModel):
    recommended: List[RecommendItem]

# ==== Cần bổ sung để fix lỗi ====
class SearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5

class SearchResultItem(BaseModel):
    id: str
    title: str
    image_url: Optional[str]
    category: Optional[str]
    status: Optional[str]
    score: float

class SearchResponse(BaseModel):
    results: List[SearchResultItem]
