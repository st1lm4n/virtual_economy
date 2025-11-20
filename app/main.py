import threading
import time
from datetime import datetime, timedelta

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import engine, get_db
from app.models import user, product, inventory, transaction
from app.schemas import user as user_schemas, product as product_schemas


class SimpleCache:
    def __init__(self):
        self._cache = {}

    def get(self, key):
        return self._cache.get(key)

    def set(self, key, value, expire=None):
        self._cache[key] = value

    def delete(self, key):
        if key in self._cache:
            del self._cache[key]


cache = SimpleCache()

# Создаем таблицы
user.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Virtual Economy API",
    description="Сервис управления виртуальной экономикой",
    version="1.0.0",
)


@app.get("/")
async def root():
    return {"message": "Virtual Economy API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# Простые endpoint'ы для тестирования
@app.post("/users/", response_model=user_schemas.UserResponse)
async def create_user(
    user_data: user_schemas.UserCreate, db: Session = Depends(get_db)
):
    # Проверяем, нет ли уже пользователя с таким username или email
    existing_user = (
        db.query(user.User)
        .filter(
            (user.User.username == user_data.username)
            | (user.User.email == user_data.email)
        )
        .first()
    )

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
async def create_product(
    product_data: product_schemas.ProductCreate, db: Session = Depends(get_db)
):
    try:
        db_product = product.Product(
            name=product_data.name,
            description=product_data.description,
            price=product_data.price,
            type=product_data.type.value,  # Сохраняем строковое значение Enum
            is_active=product_data.is_active,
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
        raise HTTPException(
            status_code=500, detail=f"Error retrieving products: {str(e)}"
        )


@app.post("/users/{user_id}/add-funds", response_model=user_schemas.UserResponse)
async def add_funds(user_id: int, request: dict, db: Session = Depends(get_db)):
    try:
        print(f"🔍 DEBUG: Starting add_funds for user {user_id}")

        amount = request.get("amount")
        idempotency_key = request.get("idempotency_key")

        if not amount or amount <= 0:
            raise HTTPException(status_code=400, detail="Amount must be positive")

        if amount > 1000000:
            raise HTTPException(status_code=400, detail="Amount exceeds maximum limit")

        # Находим пользователя
        db_user = db.query(user.User).filter(user.User.id == user_id).first()
        if not db_user:
            raise HTTPException(status_code=404, detail="User not found")

        print(
            f"🔍 DEBUG: User found: {db_user.username}, current balance: {db_user.balance}"
        )

        # Обновляем баланс
        db_user.balance += amount
        db.commit()
        db.refresh(db_user)

        print(f"🔍 DEBUG: Funds added successfully. New balance: {db_user.balance}")

        return db_user

    except HTTPException:
        # Перебрасываем HTTP исключения без изменений
        raise
    except Exception as e:
        print(f"❌ ERROR in add_funds: {str(e)}")
        import traceback

        print(f"❌ TRACEBACK: {traceback.format_exc()}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/products/{product_id}/purchase")
async def purchase_product(
    product_id: int, request: dict, db: Session = Depends(get_db)
):
    try:
        user_id = request.get("user_id")

        if not user_id:
            raise HTTPException(status_code=400, detail="user_id is required")

        # Находим пользователя и товар
        db_user = db.query(user.User).filter(user.User.id == user_id).first()
        db_product = (
            db.query(product.Product).filter(product.Product.id == product_id).first()
        )

        if not db_user or not db_product:
            raise HTTPException(status_code=404, detail="User or product not found")

        if not db_product.is_active:
            raise HTTPException(status_code=400, detail="Product is not active")

        if db_user.balance < db_product.price:
            raise HTTPException(status_code=400, detail="Insufficient funds")

        # Для permanent товаров проверяем дубликаты
        if db_product.type == "permanent":
            existing_inventory = (
                db.query(inventory.Inventory)
                .filter(
                    inventory.Inventory.user_id == user_id,
                    inventory.Inventory.product_id == product_id,
                )
                .first()
            )
            if existing_inventory:
                raise HTTPException(
                    status_code=400, detail="User already owns this permanent product"
                )

        # Атомарная операция
        # 1. Списание средств
        db_user.balance -= db_product.price

        # 2. Добавление в инвентарь
        if db_product.type == "consumable":
            # Ищем существующую запись и увеличиваем quantity
            existing_item = (
                db.query(inventory.Inventory)
                .filter(
                    inventory.Inventory.user_id == user_id,
                    inventory.Inventory.product_id == product_id,
                )
                .first()
            )

            if existing_item:
                existing_item.quantity += 1
            else:
                new_inventory = inventory.Inventory(
                    user_id=user_id, product_id=product_id, quantity=1
                )
                db.add(new_inventory)
        else:  # permanent
            new_inventory = inventory.Inventory(
                user_id=user_id, product_id=product_id, quantity=1
            )
            db.add(new_inventory)

        db.commit()
        db.refresh(db_user)

        # Инвалидируем кэши
        cache.delete(f"user_balance_{user_id}")
        cache.delete(f"user_inventory_{user_id}")

        return {
            "success": True,
            "new_balance": db_user.balance,
            "product_name": db_product.name,
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ ERROR in purchase_product: {str(e)}")
        import traceback

        print(f"❌ TRACEBACK: {traceback.format_exc()}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Purchase failed: {str(e)}")


@app.get("/users/{user_id}/inventory")
async def get_inventory(user_id: int, db: Session = Depends(get_db)):
    # Проверяем кэш
    cache_key = f"user_inventory_{user_id}"
    cached_inventory = cache.get(cache_key)
    if cached_inventory:
        return cached_inventory

    # Проверяем пользователя
    db_user = db.query(user.User).filter(user.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    # Получаем инвентарь с информацией о товарах
    inventory_items = (
        db.query(inventory.Inventory, product.Product)
        .join(product.Product, inventory.Inventory.product_id == product.Product.id)
        .filter(inventory.Inventory.user_id == user_id)
        .all()
    )

    # Группируем consumable товары
    consumable_items = {}
    permanent_items = []

    for inv_item, prod_item in inventory_items:
        item_data = {
            "id": inv_item.id,
            "user_id": inv_item.user_id,
            "product_id": inv_item.product_id,
            "quantity": inv_item.quantity,
            "purchased_at": inv_item.purchased_at,
            "product_name": prod_item.name,
            "product_description": prod_item.description,
            "product_price": prod_item.price,
            "product_type": prod_item.type,
        }

        if prod_item.type == "consumable":
            if prod_item.id in consumable_items:
                consumable_items[prod_item.id]["quantity"] += inv_item.quantity
            else:
                consumable_items[prod_item.id] = item_data
        else:
            permanent_items.append(item_data)

    result = {
        "consumable": list(consumable_items.values()),
        "permanent": permanent_items,
    }

    # Кэшируем на 5 минут
    cache.set(cache_key, result, expire=300)

    return result


@app.post("/products/{product_id}/use")
async def use_product(product_id: int, request: dict, db: Session = Depends(get_db)):
    try:
        user_id = request.get("user_id")

        if not user_id:
            raise HTTPException(status_code=400, detail="user_id is required")

        # Находим товар в инвентаре пользователя
        inventory_item = (
            db.query(inventory.Inventory)
            .filter(
                inventory.Inventory.user_id == user_id,
                inventory.Inventory.product_id == product_id,
            )
            .first()
        )

        if not inventory_item:
            raise HTTPException(
                status_code=404, detail="Product not found in inventory"
            )

        # Проверяем что товар consumable
        db_product = (
            db.query(product.Product).filter(product.Product.id == product_id).first()
        )
        if db_product.type != "consumable":
            raise HTTPException(
                status_code=400, detail="Only consumable products can be used"
            )

        if inventory_item.quantity <= 0:
            raise HTTPException(status_code=400, detail="No quantity left")

        # Уменьшаем quantity
        inventory_item.quantity -= 1

        # Если quantity достигло 0, удаляем запись
        if inventory_item.quantity == 0:
            db.delete(inventory_item)

        db.commit()

        # Инвалидируем кэш инвентаря
        cache.delete(f"user_inventory_{user_id}")

        return {
            "success": True,
            "remaining_quantity": (
                inventory_item.quantity if inventory_item.quantity > 0 else 0
            ),
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ ERROR in use_product: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/analytics/popular-products")
async def get_popular_products(db: Session = Depends(get_db)):
    try:
        # Временно возвращаем пустой список, так как транзакций пока нет
        return []

    except Exception as e:
        print(f"❌ ERROR in popular-products: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Error retrieving popular products: {str(e)}"
        )


def background_cache_cleaner():
    """Фоновая задача для сброса кэша инвентаря раз в день"""
    while True:
        time.sleep(86400)  # 24 часа
        # Удаляем все кэши инвентаря
        for key in list(cache._cache.keys()):
            if key.startswith("user_inventory_"):
                cache.delete(key)
        print("✅ Daily cache cleanup completed")


# Запускаем фоновую задачу при старте приложения
@app.on_event("startup")
async def startup_event():
    thread = threading.Thread(target=background_cache_cleaner, daemon=True)
    thread.start()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
