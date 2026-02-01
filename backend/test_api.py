"""
Quick test script for the refactored DataSpark API
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    print(f"Health Check: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_root():
    """Test root endpoint"""
    response = requests.get(f"{BASE_URL}/")
    print(f"Root: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_register():
    """Test user registration"""
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword123",
        "first_name": "Test",
        "last_name": "User"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    print(f"Register: {response.status_code}")
    if response.status_code == 201:
        print("✅ Registration successful")
        print(json.dumps(response.json(), indent=2))
    else:
        print("❌ Registration failed")
        print(response.text)

if __name__ == "__main__":
    print("🧪 Testing DataSpark API...")
    print("=" * 50)
    
    try:
        test_root()
        print("\n" + "-" * 30 + "\n")
        
        test_health()
        print("\n" + "-" * 30 + "\n")
        
        test_register()
        
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Test failed: {e}")