from sqlalchemy import Column, Integer, String, Boolean

from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(String, nullable=True)
    price = Column(Integer, nullable=False)
    type = Column(String, nullable=False)  # Просто строка, а не Enum
    is_active = Column(Boolean, default=True)
