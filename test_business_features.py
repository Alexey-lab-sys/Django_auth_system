# test_business_features.py
import requests
import json

def test_business_features(email, password):
    base_url = "http://localhost:8000/api/auth"
    
    print(f"\n🧪 Testing business features for {email}")
    print("=" * 50)
    
    # Логин
    login_data = {"email": email, "password": password}
    response = requests.post(f"{base_url}/login/", json=login_data)
    
    if response.status_code != 200:
        print(f"❌ Login failed: {response.status_code}")
        return
    
    token = response.json().get('token')
    headers = {'Authorization': f'Token {token}'}
    
    print(f"✅ Logged in as {email}")
    
    # Тестируем бизнес-функции
    business_endpoints = [
        ('documents', 'GET', 'Document list'),
        ('documents/create', 'POST', 'Create document'),
        ('reports', 'GET', 'Report list'),
        ('reports/generate', 'POST', 'Generate report'),
        ('billing', 'GET', 'Billing info'),
        ('settings', 'GET', 'Settings list'),
        ('audit', 'GET', 'Audit logs'),
        ('admin/dashboard', 'GET', 'Admin dashboard'),
    ]
    
    for endpoint, method, description in business_endpoints:
        try:
            if method == 'GET':
                response = requests.get(f"{base_url}/{endpoint}/", headers=headers)
            else:  # POST
                response = requests.post(f"{base_url}/{endpoint}/", headers=headers, json={})
            
            status_emoji = "✅" if response.status_code in [200, 201] else "❌"
            print(f"{status_emoji} {description}: {response.status_code}")
            
            if response.status_code == 403:
                print(f"   ⚠️  Access denied - insufficient permissions")
            elif response.status_code >= 500:
                print(f"   🔧 Server error - endpoint might need implementation")
            elif response.status_code == 200:
                # Покажем немного данных для успешных запросов
                try:
                    data = response.json()
                    if 'message' in data:
                        print(f"   📝 {data['message']}")
                except:
                    pass
                
        except Exception as e:
            print(f"❌ {description}: Error - {e}")
    
    # Выход
    requests.post(f"{base_url}/logout/", headers=headers)
    print("✅ Logged out")

def test_all_users_business_features():
    test_users = [
        {"email": "super@example.com", "password": "super123"},
        {"email": "admin@example.com", "password": "admin123"},
        {"email": "user@example.com", "password": "user123"},
    ]
    
    print("🚀 BUSINESS FEATURES TEST")
    print("=" * 60)
    
    for user in test_users:
        test_business_features(user['email'], user['password'])

if __name__ == "__main__":
    test_all_users_business_features()