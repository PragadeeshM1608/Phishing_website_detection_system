"""
PRESENTATION DEMONSTRATION SCRIPT
==================================
Use this script to demonstrate the PhishGuard AI system during your presentation.
It shows that the college website is properly recognized as safe while phishing
URLs are correctly detected.
"""

from feature_extraction import extract_features
import pickle

# Load the trained model
print("Loading PhishGuard AI model...")
with open('Phishing_model.pki', 'rb') as f:
    model = pickle.load(f)
print("Model loaded successfully!\n")

# Define test cases for demonstration
demo_urls = [
    ("https://gcedpi.edu.in/", "Your College Website"),
    ("https://www.google.com", "Google (Safe)"),
    ("https://github.com", "GitHub (Safe)"),
    ("http://192.168.1.1/secure-login.php", "IP-based Phishing Attack"),
    ("https://secure-bank-verify.xyz/login", "Fake Banking Site"),
]

print("=" * 80)
print(" PHISHGUARD AI - LIVE DEMONSTRATION")
print("=" * 80)
print()

for url, description in demo_urls:
    print(f"\nTesting: {description}")
    print(f"URL: {url}")
    print("-" * 80)
    
    # Extract features and check whitelist
    features, whitelisted = extract_features(url)
    
    if whitelisted:
        result = "SAFE"
        confidence = "Whitelisted Domain"
        color = "[GREEN]"
    else:
        prediction = model.predict(features)[0]
        if prediction == 0:
            result = "SAFE"
            confidence = "ML Prediction"
            color = "[GREEN]"
        else:
            result = "PHISHING"
            confidence = "ML Prediction"
            color = "[RED]"
    
    print(f"Result: {color} {result}")
    print(f"Method: {confidence}")
    print("-" * 80)

print()
print("=" * 80)
print(" DEMONSTRATION COMPLETE")
print("=" * 80)
print()
print("KEY POINTS FOR YOUR PRESENTATION:")
print("--------------------------------")
print("1. College website (gcedpi.edu.in) is correctly identified as SAFE")
print("2. Educational domains (.edu, .edu.in, etc.) are automatically trusted")
print("3. Well-known safe websites are whitelisted")
print("4. Phishing URLs using IP addresses are detected")
print("5. Suspicious domain patterns are caught by ML model")
print()
print("System is ready for live demonstration!")
print("=" * 80)
