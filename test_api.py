"""
test_api.py – Automated tests for the Smart Expense Tracker API
Run the Flask app first: python app.py
Then run: python test_api.py
"""

import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test(description, response, expected_status=200):
    status = "✅" if response.status_code == expected_status else "❌"
    print(f"{status} {description} [{response.status_code}]")
    print(f"   {json.dumps(response.json(), indent=2)}\n")

print("=" * 50)
print("  🧪 Testing Smart Expense Tracker API")
print("=" * 50 + "\n")

# Test 1: Home
test("GET /", requests.get(f"{BASE_URL}/"))

# Test 2: Add income
test("POST /transactions (income)", 
     requests.post(f"{BASE_URL}/transactions", json={
         "type": "income", "amount": 50000,
         "category": "Salary", "description": "Monthly salary", "date": "2026-06-01"
     }), 201)

# Test 3: Add expenses
requests.post(f"{BASE_URL}/transactions", json={
    "type": "expense", "amount": 12000,
    "category": "Rent", "description": "June rent", "date": "2026-06-01"
})
requests.post(f"{BASE_URL}/transactions", json={
    "type": "expense", "amount": 3500,
    "category": "Food", "description": "Groceries", "date": "2026-06-05"
})
requests.post(f"{BASE_URL}/transactions", json={
    "type": "expense", "amount": 1500,
    "category": "Transport", "date": "2026-06-10"
})

# Test 4: Get all
test("GET /transactions", requests.get(f"{BASE_URL}/transactions"))

# Test 5: Summary
test("GET /summary", requests.get(f"{BASE_URL}/summary?month=2026-06"))

# Test 6: Categories
test("GET /categories", requests.get(f"{BASE_URL}/categories"))

# Test 7: Update
test("PUT /transactions/1", 
     requests.put(f"{BASE_URL}/transactions/1", json={"amount": 55000}))

# Test 8: Delete
test("DELETE /transactions/4", requests.delete(f"{BASE_URL}/transactions/4"))

# Test 9: Error handling
test("POST with missing fields", 
     requests.post(f"{BASE_URL}/transactions", json={"type": "expense"}), 400)

print("✅ All tests done!")
