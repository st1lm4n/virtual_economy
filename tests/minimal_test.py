import requests
import random

BASE_URL = "http://localhost:8000"


def minimal_test():
    print("🎯 MINIMAL TEST - Step by Step")
    print("=" * 50)

    # 1. Создаем пользователя
    user_data = {
        "username": f"minimal_user_{random.randint(10000, 99999)}",
        "email": f"minimal_{random.randint(10000, 99999)}@example.com",
    }
    response = requests.post(f"{BASE_URL}/users/", json=user_data)
    print(f"1. Create User: {response.status_code} - {response.text}")

    if response.status_code != 200:
        return False

    user_id = response.json()["id"]

    # 2. Пополняем баланс (минимальные данные)
    fund_data = {"amount": 500}
    response = requests.post(f"{BASE_URL}/users/{user_id}/add-funds", json=fund_data)
    print(f"2. Add Funds: {response.status_code} - {response.text}")

    if response.status_code != 200:
        return False

    print("✅ MINIMAL TEST PASSED!")
    return True


if __name__ == "__main__":
    success = minimal_test()
    if not success:
        print("❌ MINIMAL TEST FAILED!")
