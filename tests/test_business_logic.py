import requests
import json
import random
import time

BASE_URL = "http://localhost:8000"


class TestVirtualEconomy:
    def __init__(self):
        self.user_id = None
        self.consumable_product_id = None
        self.permanent_product_id = None

    def setup(self):
        """Создаем тестовые данные"""
        print("🔄 Setting up test data...")

        # Создаем пользователя
        user_data = {
            "username": f"test_user_{random.randint(10000, 99999)}",
            "email": f"test_{random.randint(10000, 99999)}@example.com",
        }
        response = requests.post(f"{BASE_URL}/users/", json=user_data)
        if response.status_code == 200:
            self.user_id = response.json()["id"]
            print(f"✅ Created user: {self.user_id}")
        else:
            print(f"❌ Failed to create user: {response.text}")
            return False

        # Создаем consumable товар
        product_data = {
            "name": "Буст на день",
            "description": "Увеличивает опыт на 24 часа",
            "price": 100,
            "type": "consumable",
            "is_active": True,
        }
        response = requests.post(f"{BASE_URL}/products/", json=product_data)
        if response.status_code == 200:
            self.consumable_product_id = response.json()["id"]
            print(f"✅ Created consumable product: {self.consumable_product_id}")
        else:
            print(f"❌ Failed to create consumable product: {response.text}")
            return False

        # Создаем permanent товар
        product_data = {
            "name": "Премиум статус",
            "description": "Постоянный доступ к премиум функциям",
            "price": 500,
            "type": "permanent",
            "is_active": True,
        }
        response = requests.post(f"{BASE_URL}/products/", json=product_data)
        if response.status_code == 200:
            self.permanent_product_id = response.json()["id"]
            print(f"✅ Created permanent product: {self.permanent_product_id}")
        else:
            print(f"❌ Failed to create permanent product: {response.text}")
            return False

        return True

    def test_health(self):
        """Тест health check"""
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print(f"✅ Health check: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False

    def test_add_funds(self):
        """Тест пополнения баланса"""
        if not self.user_id:
            print("❌ No user created")
            return False

        idempotency_key = f"test_fund_{random.randint(10000, 99999)}"
        data = {"amount": 1000, "idempotency_key": idempotency_key}

        response = requests.post(
            f"{BASE_URL}/users/{self.user_id}/add-funds", json=data
        )
        if response.status_code == 200:
            print(f"✅ Add funds: +{data['amount']} coins")
            print(f"   New balance: {response.json()['balance']}")
            return True
        else:
            print(f"❌ Add funds failed: {response.status_code} - {response.text}")
            return False

    def test_purchase_consumable(self):
        """Тест покупки consumable товара"""
        if not self.user_id or not self.consumable_product_id:
            print("❌ User or product not created")
            return False

        data = {"user_id": self.user_id}
        response = requests.post(
            f"{BASE_URL}/products/{self.consumable_product_id}/purchase", json=data
        )

        if response.status_code == 200:
            result = response.json()
            print(f"✅ Purchase consumable: {result['product_name']}")
            print(f"   New balance: {result['new_balance']}")
            return True
        else:
            print(
                f"❌ Purchase consumable failed: {response.status_code} - {response.text}"
            )
            return False

    def test_purchase_permanent(self):
        """Тест покупки permanent товара"""
        if not self.user_id or not self.permanent_product_id:
            print("❌ User or product not created")
            return False

        data = {"user_id": self.user_id}
        response = requests.post(
            f"{BASE_URL}/products/{self.permanent_product_id}/purchase", json=data
        )

        if response.status_code == 200:
            result = response.json()
            print(f"✅ Purchase permanent: {result['product_name']}")
            print(f"   New balance: {result['new_balance']}")
            return True
        else:
            print(
                f"❌ Purchase permanent failed: {response.status_code} - {response.text}"
            )
            return False

    def test_get_inventory(self):
        """Тест получения инвентаря"""
        if not self.user_id:
            print("❌ No user created")
            return False

        response = requests.get(f"{BASE_URL}/users/{self.user_id}/inventory")
        if response.status_code == 200:
            inventory = response.json()
            consumable_count = len(inventory["consumable"])
            permanent_count = len(inventory["permanent"])
            print(
                f"✅ Get inventory: {consumable_count} consumable, {permanent_count} permanent items"
            )

            for item in inventory["consumable"]:
                print(f"   - {item['product_name']} (x{item['quantity']})")

            for item in inventory["permanent"]:
                print(f"   - {item['product_name']} (permanent)")

            return True
        else:
            print(f"❌ Get inventory failed: {response.status_code} - {response.text}")
            return False

    def test_use_consumable(self):
        """Тест использования consumable товара"""
        if not self.user_id or not self.consumable_product_id:
            print("❌ User or product not created")
            return False

        data = {"user_id": self.user_id}
        response = requests.post(
            f"{BASE_URL}/products/{self.consumable_product_id}/use", json=data
        )

        if response.status_code == 200:
            result = response.json()
            print(
                f"✅ Use consumable: remaining quantity {result['remaining_quantity']}"
            )
            return True
        else:
            print(f"❌ Use consumable failed: {response.status_code} - {response.text}")
            return False

    def test_popular_products(self):
        """Тест аналитики популярных товаров"""
        response = requests.get(f"{BASE_URL}/analytics/popular-products")
        if response.status_code == 200:
            popular = response.json()
            print(f"✅ Popular products: {len(popular)} items")

            for i, product in enumerate(popular, 1):
                print(
                    f"   {i}. {product['product_name']} - {product['purchase_count']} purchases"
                )

            return True
        else:
            print(
                f"❌ Popular products failed: {response.status_code} - {response.text}"
            )
            return False

    def run_all_tests(self):
        """Запуск всех тестов"""
        print("🚀 COMPREHENSIVE BUSINESS LOGIC TESTING")
        print("=" * 60)

        # Настройка тестовых данных
        if not self.setup():
            print("❌ Setup failed - cannot continue tests")
            return

        print()

        # Запуск тестов в правильном порядке
        tests = [
            ("Health Check", self.test_health),
            ("Add Funds", self.test_add_funds),
            ("Purchase Consumable", self.test_purchase_consumable),
            ("Purchase Permanent", self.test_purchase_permanent),
            ("Get Inventory", self.test_get_inventory),
            ("Use Consumable", self.test_use_consumable),
            ("Popular Products", self.test_popular_products),
        ]

        results = []
        for test_name, test_func in tests:
            print(f"🧪 {test_name}:")
            result = test_func()
            results.append((test_name, result))
            print()

        # Результаты
        print("=" * 60)
        print("📊 FINAL TEST RESULTS:")

        success_count = sum(1 for _, result in results if result)
        total_count = len(results)

        for test_name, result in results:
            status = "✅" if result else "❌"
            print(f"   {status} {test_name}")

        print(f"\n🎯 Success rate: {success_count}/{total_count}")

        if success_count == total_count:
            print("🎉 ALL TESTS PASSED! VIRTUAL ECONOMY SYSTEM IS FULLY OPERATIONAL!")
        else:
            print("⚠️  Some tests failed. Check the implementation above.")


if __name__ == "__main__":
    tester = TestVirtualEconomy()
    tester.run_all_tests()
