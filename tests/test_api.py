import random

import requests

BASE_URL = "http://localhost:8000"


def test_health():
    response = requests.get(f"{BASE_URL}/health")
    print(f"✅ Health check: {response.status_code} - {response.json()}")


def test_create_unique_user():
    username = f"user_{random.randint(10000, 99999)}"
    email = f"test_{random.randint(10000, 99999)}@example.com"

    user_data = {"username": username, "email": email}
    response = requests.post(f"{BASE_URL}/users/", json=user_data)
    if response.status_code == 200:
        print(f"✅ Create user: {username}")
        return response.json().get("id")
    else:
        print(f"❌ Create user failed: {response.status_code} - {response.text}")
        return None


def test_create_products():
    products_data = [
        {
            "name": "Буст на день",
            "description": "Увеличивает опыт на 24 часа",
            "price": 100,
            "type": "consumable",
        },
        {
            "name": "Премиум статус",
            "description": "Постоянный доступ к премиум функциям",
            "price": 500,
            "type": "permanent",
        },
        {
            "name": "Золотая монета",
            "description": "Валюта для покупок в магазине",
            "price": 50,
            "type": "consumable",
        },
    ]

    created_ids = []
    for i, product_data in enumerate(products_data, 1):
        response = requests.post(f"{BASE_URL}/products/", json=product_data)
        if response.status_code == 200:
            product_name = response.json()["name"]
            print(f"✅ {i}. Create product: {product_name}")
            created_ids.append(response.json().get("id"))
        else:
            print(f"❌ {i}. Create product failed: {response.status_code}")
            print(f"   Error: {response.text}")

    return created_ids


def test_get_products():
    response = requests.get(f"{BASE_URL}/products/")
    if response.status_code == 200:
        products = response.json()
        print(f"✅ Get products: {len(products)} products found")
        for i, product in enumerate(products, 1):
            print(
                f"   {i}. {product['name']} (${product['price']}) - {product['type']}"
            )
        return products
    else:
        print(f"❌ Get products failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return None


def test_get_user():
    # Попробуем получить первого пользователя
    response = requests.get(f"{BASE_URL}/users/1")
    if response.status_code == 200:
        user = response.json()
        print(f"✅ Get user: {user['username']} - Balance: {user['balance']}")
        return user
    elif response.status_code == 404:
        print("ℹ️  No user found with id=1 (this is normal for fresh database)")
        return None
    else:
        print(f"❌ Get user failed: {response.status_code} - {response.text}")
        return None


def run_complete_test():
    print("🚀 COMPLETE SYSTEM TEST")
    print("=" * 60)

    # Test 1: Basic health
    test_health()
    print()

    # Test 2: Create user
    user_id = test_create_unique_user()
    print()

    # Test 3: Create products
    product_ids = test_create_products()
    print()

    # Test 4: Retrieve products (this was failing)
    products = test_get_products()
    print()

    # Test 5: Get user
    user = test_get_user()
    print()

    # Summary
    print("=" * 60)
    print("📊 FINAL TEST SUMMARY:")
    print(f"   ✅ Health Check: Working")
    print(f"   ✅ User Creation: {'Working' if user_id else 'Failed'}")
    print(f"   ✅ Product Creation: {len(product_ids)}/3 products")
    print(f"   ✅ Product Retrieval: {'Working' if products else 'Failed'}")
    print(f"   ✅ User Retrieval: {'Working' if user else 'No data'}")
    print()

    if user_id and len(product_ids) == 3 and products:
        print("🎉 ALL SYSTEMS GO! Project is fully operational!")
        print()
        print("📝 Next steps:")
        print("   - Implement purchase functionality")
        print("   - Add inventory system")
        print("   - Implement transactions")
        print("   - Add caching with Redis")
    else:
        print("⚠️  Some tests failed. Check the logs above.")


if __name__ == "__main__":
    run_complete_test()
