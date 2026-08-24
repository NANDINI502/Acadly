import httpx
import json

client = httpx.Client(base_url="http://127.0.0.1:8000/api")

# 1. Login
# Note: I need the actual test user created locally.
r_login = client.post("/auth/login", json={"email": "nandinigupta1608@gmail.com", "password": "password"})
if r_login.status_code != 200:
    print("Login failed:", r_login.text)
    exit(1)
    
token = r_login.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# 2. Create Assignment (will use 3 mock students if no roster)
data = {
    "subject": "Bulk Test",
    "num_questions": 3,
    "total_marks": 10,
    "topics": ["Testing Bulk Emails"]
}

r_assign = client.post("/assignments", data={"assignment_data": json.dumps(data)}, headers=headers)
print("Assignment status:", r_assign.status_code)
print(json.dumps(r_assign.json(), indent=2))
