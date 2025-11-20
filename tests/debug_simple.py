import sys
import os
import requests
import random

# Добавляем корневую директорию в путь Python
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_URL = "http://localhost:8000"


def debug_add_funds():
    """Простой тест пополнения баланса"""
    print("🧪 Testing add_funds with minimal data...")

    # Сначала создаем пользователя
    user_data = {
        "username": f"debug_user_{random.randint(10000, 99999)}",
        "email": f"debug_{random.randint(10000, 99999)}@example.com",
    }
    user_response = requests.post(f"{BASE_URL}/users/", json=user_data)

    if user_response.status_code != 200:
        print(f"❌ Failed to create user: {user_response.text}")
        return

    user_id = user_response.json()["id"]
    print(f"✅ Created user: {user_id}")

    # Тестируем пополнение
    fund_data = {
        "amount": 100,
        "idempotency_key": f"debug_key_{random.randint(10000, 99999)}",
    }

    print(f"🔍 Sending add_funds request: {fund_data}")
    response = requests.post(f"{BASE_URL}/users/{user_id}/add-funds", json=fund_data)

    print(f"📡 Response status: {response.status_code}")
    print(f"📡 Response text: {response.text}")

    if response.status_code == 200:
        print("✅ add_funds SUCCESS!")
        print(f"💰 New balance: {response.json()['balance']}")
    else:
        print("❌ add_funds FAILED!")


def debug_popular_products():
    """Простой тест аналитики"""
    print("\n🧪 Testing popular-products...")

    response = requests.get(f"{BASE_URL}/analytics/popular-products")

    print(f"📡 Response status: {response.status_code}")
    print(f"📡 Response text: {response.text}")

    if response.status_code == 200:
        print("✅ popular-products SUCCESS!")
        data = response.json()
        print(f"📊 Found {len(data)} popular products")
    else:
        print("❌ popular-products FAILED!")


if __name__ == "__main__":
    debug_add_funds()
    debug_popular_products()
