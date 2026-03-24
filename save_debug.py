import pickle
import sys
from feature_extraction import extract_features

# Redirect output to file
output_file = open('DEBUG_RESULTS.txt', 'w')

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

output_file.write("="*80 + "\n")
output_file.write("PhishGuard AI - Prediction Debug Report\n")
output_file.write("="*80 + "\n\n")

for url in test_urls:
    output_file.write("="*80 + "\n")
    output_file.write(f"URL: {url}\n")
    output_file.write("="*80 + "\n\n")
    
    # Extract features
    features, whitelisted = extract_features(url)
    
    output_file.write(f"Whitelisted: {whitelisted}\n")
    
    if whitelisted:
        output_file.write("Result: SAFE (Whitelisted - ML model bypassed)\n")
    else:
        # Get prediction
        prediction = model.predict(features)[0]
        probability = model.predict_proba(features)[0]
        
        output_file.write(f"\nML Model Prediction: {prediction}\n")
        output_file.write(f"Probability [Legit, Phishing]: [{probability[0]:.4f}, {probability[1]:.4f}]\n")
        output_file.write(f"Result: {'PHISHING (UNSAFE)' if prediction == 1 else 'LEGITIMATE (SAFE)'}\n")
        
        # Show some key features
        output_file.write(f"\nKey Features:\n")
        output_file.write(f"  URL Length: {features.iloc[0]['url_length']}\n")
        output_file.write(f"  Domain Length: {features.iloc[0]['domain_length']}\n")
        output_file.write(f"  IP Address Detection: {features.iloc[0]['having_special_characters_in_domain']}\n")
        output_file.write(f"  Sensitive Keywords: {features.iloc[0]['number_of_special_characters_in_subdomain']}\n")
        output_file.write(f"  URL Entropy: {features.iloc[0]['entropy_of_url']:.2f}\n")
        output_file.write(f"  Domain Entropy: {features.iloc[0]['entropy_of_domain']:.2f}\n")
        output_file.write(f"  Number of Dots: {features.iloc[0]['number_of_dots_in_url']}\n")
        output_file.write(f"  Number of Digits: {features.iloc[0]['number_of_digits_in_url']}\n")
        output_file.write(f"  Number of Hyphens: {features.iloc[0]['number_of_hyphens_in_url']}\n")
    
    output_file.write("\n")

output_file.write("="*80 + "\n")
output_file.write("Debug report saved successfully\n")
output_file.write("="*80 + "\n")

output_file.close()
print("Debug report saved to DEBUG_RESULTS.txt")
