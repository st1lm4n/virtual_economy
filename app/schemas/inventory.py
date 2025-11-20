from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class InventoryBase(BaseModel):
    quantity: int


class InventoryResponse(InventoryBase):
    id: int
    user_id: int
    product_id: int
    purchased_at: datetime
    product_name: str
    product_description: Optional[str]
    product_price: int
    product_type: str

    class Config:
        from_attributes = True
