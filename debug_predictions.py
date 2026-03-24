import pickle
from feature_extraction import extract_features

# Load the model
with open('Phishing_model.pki', 'rb') as f:
    model = pickle.load(f)

# Test URLs
test_urls = [
    "https://www.google.com",
    "http://192.168.1.1/secure-login.php",
    "https://verify-account-secure-amazon.xyz/login",
    "http://paypal-security-update-12345.com"
]

print("="*80)
print("PhishGuard AI - Prediction Debug Report")
print("="*80)

for url in test_urls:
    print(f"\n{'='*80}")
    print(f"URL: {url}")
    print(f"{'='*80}")
    
    # Extract features
    features, whitelisted = extract_features(url)
    
    print(f"\nWhitelisted: {whitelisted}")
    
    if whitelisted:
        print("Result: SAFE (Whitelisted - ML model bypassed)")
    else:
        # Get prediction
        prediction = model.predict(features)[0]
        
        print(f"\nML Model Prediction: {prediction}")
        
        # Safely handle probability for models that support it
        if hasattr(model, 'predict_proba'):
            probability = model.predict_proba(features)[0]
            print(f"Probability [Legit, Phishing]: {probability}")
        elif hasattr(model, 'decision_function'):
            score = model.decision_function(features)[0]
            print(f"Decision Score: {score}")
            
        print(f"Result: {'PHISHING' if prediction == 1 else 'SAFE'}")
        
        # Show some key features
        print(f"\nKey Features:")
        print(f"  URL Length: {features.iloc[0]['url_length']}")
        print(f"  Domain Length: {features.iloc[0]['domain_length']}")
        print(f"  IP Address Detection: {features.iloc[0]['having_special_characters_in_domain']}")
        print(f"  Sensitive Keywords: {features.iloc[0]['number_of_special_characters_in_subdomain']}")
        print(f"  URL Entropy: {features.iloc[0]['entropy_of_url']:.2f}")
        print(f"  Domain Entropy: {features.iloc[0]['entropy_of_domain']:.2f}")
        print(f"  Number of Dots: {features.iloc[0]['number_of_dots_in_url']}")
        print(f"  Number of Digits: {features.iloc[0]['number_of_digits_in_url']}")

print(f"\n{'='*80}\n")
