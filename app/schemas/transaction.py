from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class TransactionBase(BaseModel):
    amount: int
    status: str


class TransactionCreate(BaseModel):
    amount: int
    product_id: Optional[int] = None
    idempotency_key: Optional[str] = None


class TransactionResponse(TransactionBase):
    id: int
    user_id: int
    product_id: Optional[int]
    created_at: datetime
    idempotency_key: Optional[str]

    class Config:
        from_attributes = True
