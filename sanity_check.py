import requests
import json
import time

base_url = "http://127.0.0.1:5000"

print("--- Step 1: Performing Test Scan ---")
try:
    data = {'url': 'https://www.wikipedia.org'}
    response = requests.post(f"{base_url}/predict", data=data, timeout=10)
    print(f"Predict Status: {response.status_code}")
except Exception as e:
    print(f"Error during scan: {e}")

print("\n--- Step 2: Checking scans_history.json ---")
history_file = r'c:\Users\ganap\Desktop\Phishing_Detection_Project\scans_history.json'
try:
    with open(history_file, 'r', encoding='utf-8') as f:
        history = json.load(f)
        print(f"Total scans in history: {len(history)}")
        print(f"Latest scan: {history[-1]}")
except Exception as e:
    print(f"Error reading history: {e}")

print("\n--- Step 3: Verifying Health Endpoint ---")
try:
    response = requests.get(f"{base_url}/health", timeout=5)
    print(f"Health Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error checking health: {e}")
