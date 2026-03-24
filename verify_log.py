import requests
import json

base_url = "http://127.0.0.1:5000"

print("--- Testing /predict endpoint ---")
data = {'url': 'https://google.com'}
response = requests.post(f"{base_url}/predict", data=data)
print(f"Status Code: {response.status_code}")

print("\n--- Testing /api/predict endpoint ---")
payload = {'url': 'http://192.168.1.1/secure-login.php'}
headers = {'Content-Type': 'application/json'}
response = requests.post(f"{base_url}/api/predict", json=payload, headers=headers)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.text}")

print("\n--- Verifying scans_history.json ---")
history_file = r'c:\Users\ganap\Desktop\Phishing_Detection_Project\scans_history.json'
with open(history_file, 'r', encoding='utf-8') as f:
    history = json.load(f)
    print(f"Total scans logged: {len(history)}")
    print(f"Last scan: {history[-1]}")
