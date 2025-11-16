import requests
import json
import time
import sys

def test_business_functions(email, password):
    base_url = "http://localhost:8000/api/auth"
    
    print(f"\n1. 🔑 Logging in as {email}...")
    
    # Данные для логина
    login_data = {
        "email": email,
        "password": password
    }
    
    try:
        # Проверяем доступность сервера
        print("   Checking server availability...")
        try:
            health_check = requests.get(f"{base_url}/", timeout=5)
            print(f"   Server response: {health_check.status_code}")
        except requests.exceptions.ConnectionError:
            print("❌ Server is not running! Please start it with: python manage.py runserver")
            return None
        except requests.exceptions.Timeout:
            print("❌ Server timeout! Make sure it's running.")
            return None
        
        # Пытаемся логиниться
        print("   Sending login request...")
        response = requests.post(
            f"{base_url}/login/", 
            json=login_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                token = data.get('token')
                if token:
                    print(f"✅ Login successful. Token: {token[:20]}...")
                    headers = {'Authorization': f'Token {token}'}
                    
                    # Тестируем доступ к профилю
                    print("\n2. 👤 Testing profile access...")
                    profile_response = requests.get(f"{base_url}/profile/", headers=headers)
                    print(f"   Profile status: {profile_response.status_code}")
                    
                    # Тестируем доступ к разрешениям
                    print("\n3. 🔐 Testing permissions access...")
                    perm_response = requests.get(f"{base_url}/permissions/", headers=headers)
                    print(f"   Permissions status: {perm_response.status_code}")
                    
                    if perm_response.status_code == 200:
                        perm_data = perm_response.json()
                        print(f"   Permissions: {perm_data.get('permissions', [])}")
                        print(f"   Role: {perm_data.get('role', 'None')}")
                    
                    return headers
                    
                else:
                    print(f"❌ No token in response: {data}")
            except json.JSONDecodeError as e:
                print(f"❌ JSON decode error: {e}")
                print(f"   Response content: {response.text[:500]}")
        else:
            print(f"❌ Login failed with status {response.status_code}")
            print(f"   Response: {response.text[:500]}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Please run: python manage.py runserver")
    except requests.exceptions.Timeout:
        print("❌ Request timeout. Server might be overloaded.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    
    return None

def test_all_users():
    test_users = [
        {"email": "super@example.com", "password": "super123"},
        {"email": "admin@example.com", "password": "admin123"},
        {"email": "user@example.com", "password": "user123"},
    ]
    
    print("🚀 STARTING BUSINESS FUNCTIONS TEST")
    print("=" * 50)
    
    for user in test_users:
        print(f"\n{'='*30}")
        print(f"=== TESTING: {user['email']} ===")
        print(f"{'='*30}")
        
        headers = test_business_functions(user['email'], user['password'])
        
        if headers:
            print(f"\n✅ SUCCESS: {user['email']} can access business functions")
        else:
            print(f"\n❌ FAILED: {user['email']} cannot access business functions")

if __name__ == "__main__":
    # Проверяем аргументы командной строки
    if len(sys.argv) > 1 and sys.argv[1] == "--check-server":
        try:
            response = requests.get("http://localhost:8000/api/auth/", timeout=5)
            print(f"✅ Server is running (Status: {response.status_code})")
        except:
            print("❌ Server is not running")
    else:
        test_all_users()
