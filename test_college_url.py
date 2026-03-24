"""Test script to check the prediction for college website"""
import pickle
from feature_extraction import extract_features

# Load model
with open('Phishing_model.pki', 'rb') as file:
    model = pickle.load(file)

# Test college URL
url = 'https://gcedpi.edu.in/'
features, whitelisted = extract_features(url)

print("="*60)
print(f"Testing URL: {url}")
print("="*60)
print(f"Whitelisted: {whitelisted}")
print(f"\nFeature extraction preview:")
print(features)

if not whitelisted:
    prediction = model.predict(features)[0]
    print(f"\nModel Prediction: {prediction}")
    print(f"Result: {'PHISHING (1)' if prediction == 1 else 'SAFE (0)'}")
else:
    print("\nResult: SAFE (Whitelisted)")

print("\n" + "="*60)
print("Feature Analysis:")
print("="*60)
print(f"URL Length: {features['url_length'].values[0]}")
print(f"Domain Length: {features['domain_length'].values[0]}")
print(f"Has Path: {features['having_path'].values[0]}")
print(f"URL Entropy: {features['entropy_of_url'].values[0]:.2f}")
print(f"Domain Entropy: {features['entropy_of_domain'].values[0]:.2f}")
print(f"Sensitive Keywords: {features['number_of_special_characters_in_subdomain'].values[0]}")
