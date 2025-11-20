from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, validator


class ProductType(str, Enum):
    CONSUMABLE = "consumable"
    PERMANENT = "permanent"


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: int = Field(gt=0, description="Price must be greater than 0")
    type: ProductType
    is_active: bool = True

    @validator("type", pre=True)
    def validate_type(cls, v):
        if isinstance(v, str) and v not in ["consumable", "permanent"]:
            raise ValueError('Type must be "consumable" or "permanent"')
        return v


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int

    class Config:
        from_attributes = True
