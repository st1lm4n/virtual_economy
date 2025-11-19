from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import engine, get_db
from app.models import user, product, inventory, transaction
from app.schemas import user as user_schemas, product as product_schemas

# Создаем таблицы
user.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Virtual Economy API",
    description="Сервис управления виртуальной экономикой",
    version="1.0.0"
)


@app.get("/")
async def root():
    return {"message": "Virtual Economy API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# Простые endpoint'ы для тестирования
@app.post("/users/", response_model=user_schemas.UserResponse)
async def create_user(user_data: user_schemas.UserCreate, db: Session = Depends(get_db)):
    # Проверяем, нет ли уже пользователя с таким username или email
    existing_user = db.query(user.User).filter(
        (user.User.username == user_data.username) |
        (user.User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already exists")

    db_user = user.User(**user_data.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.get("/users/{user_id}", response_model=user_schemas.UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(user.User).filter(user.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@app.post("/products/", response_model=product_schemas.ProductResponse)
async def create_product(product_data: product_schemas.ProductCreate, db: Session = Depends(get_db)):
    try:
        db_product = product.Product(
            name=product_data.name,
            description=product_data.description,
            price=product_data.price,
            type=product_data.type.value,  # Сохраняем строковое значение Enum
            is_active=product_data.is_active
        )
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/products/", response_model=list[product_schemas.ProductResponse])
async def get_products(db: Session = Depends(get_db)):
    try:
        products = db.query(product.Product).all()
        return products  # Pydantic автоматически преобразует строки в Enum
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving products: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)