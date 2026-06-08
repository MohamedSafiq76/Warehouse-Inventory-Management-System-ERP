import urllib.request
import urllib.error
import json

base_url = 'http://127.0.0.1:8000'

def test_endpoints():
    # Login
    req = urllib.request.Request(f"{base_url}/api/auth/login/", 
        data=json.dumps({"email":"admin@warehouse.com","password":"admin123"}).encode('utf-8'),
        headers={'Content-Type': 'application/json'},
        method='POST'
    )
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            token = data['access']
            print("Login successful.")
    except Exception as e:
        print(f"Login failed: {e}")
        return

    # Post requests
    post_tests = [
        (
            "/api/products/categories/", 
            {"name": "Test Category", "description": "A test category"}
        ),
        (
            "/api/products/products/", 
            {
                "name": "Test Product", 
                "sku": "TEST-001", 
                "category": 1, 
                "unit_price": "100.00", 
                "unit_of_measure": "PIECE",
                "reorder_level": 10
            }
        ),
        (
            "/api/warehouses/", 
            {
                "name": "Test Warehouse",
                "code": "WH-TEST",
                "address": "123 Test St",
                "city": "Test City",
                "state": "Test State",
                "country": "Test Country"
            }
        ),
        (
            "/api/transactions/",
            {
                "transaction_type": "STOCK_IN",
                "product": 1,
                "warehouse": 1,
                "quantity": 10,
                "notes": "Test stock in"
            }
        )
    ]

    for ep, payload in post_tests:
        req = urllib.request.Request(f"{base_url}{ep}",
            data=json.dumps(payload).encode('utf-8'),
            headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'},
            method='POST'
        )
        try:
            with urllib.request.urlopen(req) as response:
                print(f"SUCCESS (POST): {ep} - {response.status}")
        except urllib.error.HTTPError as e:
            print(f"FAILED (POST): {ep} - {e.code} - {e.read().decode()}")
        except Exception as e:
            print(f"FAILED (POST): {ep} - {e}")

if __name__ == '__main__':
    test_endpoints()
