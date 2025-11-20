import sys
import os

# Добавляем корневую директорию проекта в sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine
from app.models.user import User
from app.models.product import Product
from app.models.inventory import Inventory
from app.models.transaction import Transaction
import sqlalchemy


def check_database():
    db = SessionLocal()
    try:
        # Проверяем существование таблиц
        inspector = sqlalchemy.inspect(engine)
        tables = inspector.get_table_names()
        print(f"📊 Tables in database: {tables}")

        # Проверяем пользователей
        users = db.query(User).all()
        print(f"👥 Users: {len(users)}")
        for user in users:
            print(f"   - {user.username} (ID: {user.id}, Balance: {user.balance})")

        # Проверяем товары
        products = db.query(Product).all()
        print(f"📦 Products: {len(products)}")
        for product in products:
            print(
                f"   - {product.name} (ID: {product.id}, Price: {product.price}, Type: {product.type})"
            )

        # Проверяем транзакции
        transactions = db.query(Transaction).all()
        print(f"💰 Transactions: {len(transactions)}")
        for trans in transactions:
            print(
                f"   - User {trans.user_id}, Amount: {trans.amount}, Status: {trans.status}"
            )

        # Проверяем инвентарь
        inventory = db.query(Inventory).all()
        print(f"🎒 Inventory: {len(inventory)}")
        for inv in inventory:
            print(
                f"   - User {inv.user_id}, Product {inv.product_id}, Quantity: {inv.quantity}"
            )

    except Exception as e:
        print(f"❌ Error checking database: {e}")
        import traceback

        print(f"TRACEBACK: {traceback.format_exc()}")
    finally:
        db.close()


if __name__ == "__main__":
    check_database()
