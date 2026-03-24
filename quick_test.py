"""Quick test for college website"""
from feature_extraction import extract_features
import pickle

# Load model
with open('Phishing_model.pki', 'rb') as f:
    model = pickle.load(f)

# Test the college URL
url = 'https://gcedpi.edu.in/'
features, whitelisted = extract_features(url)

print("Testing:", url)
print("Whitelisted:", whitelisted)

if whitelisted:
    print("Result: SAFE (Whitelisted - No ML needed)")
else:
    pred = model.predict(features)[0]
    print("Result:", "PHISHING" if pred == 1 else "SAFE (ML Prediction)")
