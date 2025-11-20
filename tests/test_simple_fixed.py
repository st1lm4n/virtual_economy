import requests
import random

BASE_URL = "http://localhost:8000"


def test_basic_flow():
    """Простой тест основного потока: пользователь -> пополнение -> покупка"""
    print("🚀 Testing Basic User Flow")
    print("=" * 50)

    # 1. Создаем пользователя
    user_data = {
        "username": f"flow_user_{random.randint(10000, 99999)}",
        "email": f"flow_{random.randint(10000, 99999)}@example.com",
    }
    user_response = requests.post(f"{BASE_URL}/users/", json=user_data)
    if user_response.status_code != 200:
        print(f"❌ Failed to create user: {user_response.text}")
        return False

    user_id = user_response.json()["id"]
    print(f"✅ 1. Created user: {user_id}")

    # 2. Создаем товар
    product_data = {
        "name": "Тестовый товар",
        "description": "Для тестирования потока",
        "price": 150,
        "type": "consumable",
        "is_active": True,
    }
    product_response = requests.post(f"{BASE_URL}/products/", json=product_data)
    if product_response.status_code != 200:
        print(f"❌ Failed to create product: {product_response.text}")
        return False

    product_id = product_response.json()["id"]
    print(f"✅ 2. Created product: {product_id}")

    # 3. Пополняем баланс
    fund_data = {
        "amount": 1000,
        "idempotency_key": f"test_key_{random.randint(10000, 99999)}",
    }
    fund_response = requests.post(
        f"{BASE_URL}/users/{user_id}/add-funds", json=fund_data
    )
    if fund_response.status_code != 200:
        print(f"❌ Failed to add funds: {fund_response.text}")
        return False

    new_balance = fund_response.json()["balance"]
    print(f"✅ 3. Added funds. New balance: {new_balance}")

    # 4. Покупаем товар
    purchase_data = {"user_id": user_id}
    purchase_response = requests.post(
        f"{BASE_URL}/products/{product_id}/purchase", json=purchase_data
    )
    if purchase_response.status_code != 200:
        print(f"❌ Failed to purchase: {purchase_response.text}")
        return False

    purchase_result = purchase_response.json()
    print(f"✅ 4. Purchased product. New balance: {purchase_result['new_balance']}")

    # 5. Проверяем инвентарь
    inventory_response = requests.get(f"{BASE_URL}/users/{user_id}/inventory")
    if inventory_response.status_code != 200:
        print(f"❌ Failed to get inventory: {inventory_response.text}")
        return False

    inventory = inventory_response.json()
    consumable_count = len(inventory["consumable"])
    permanent_count = len(inventory["permanent"])
    print(
        f"✅ 5. Inventory check: {consumable_count} consumable, {permanent_count} permanent"
    )

    # 6. Используем товар
    use_data = {"user_id": user_id}
    use_response = requests.post(f"{BASE_URL}/products/{product_id}/use", json=use_data)
    if use_response.status_code != 200:
        print(f"❌ Failed to use product: {use_response.text}")
        return False

    use_result = use_response.json()
    print(f"✅ 6. Used product. Remaining: {use_result['remaining_quantity']}")

    print("=" * 50)
    print("🎉 BASIC FLOW TEST PASSED!")
    return True


if __name__ == "__main__":
    success = test_basic_flow()
    if not success:
        print("❌ Basic flow test failed!")
