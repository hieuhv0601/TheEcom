# app/schema/product.py

from pydantic import BaseModel
from typing import Optional

class Product(BaseModel):
    id: str
    title: str
    description: str
    categoryId: Optional[int] = None
    price: Optional[float] = None
    isAuction: Optional[bool] = False
    status: Optional[str] = "available"
    quantity: Optional[int] = 1
