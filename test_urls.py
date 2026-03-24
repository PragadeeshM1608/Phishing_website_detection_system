"""
PhishGuard AI - URL Testing Suite
==================================

This script tests the phishing detection system with various URL examples
to demonstrate the 41-feature extraction and model prediction capabilities.
"""

import pickle
import numpy as np
from feature_extraction import extract_features, get_feature_names, WHITELIST
from urllib.parse import urlparse


def load_model():
    """Load the trained Random Forest model."""
    try:
        with open('Phishing_model.pki', 'rb') as file:
            model = pickle.load(file)
        print("✅ Model loaded successfully!\n")
        return model
    except FileNotFoundError:
        print("❌ Error: Phishing_model.pki not found.")
        print("   Run 'python train_model.py' first to train the model.\n")
        return None


def test_single_url(url, model):
    """Test a single URL and display detailed results."""
    print(f"\n{'='*70}")
    print(f"🔍 Testing URL: {url}")
    print(f"{'='*70}")
    
    # Extract features
    features, is_whitelisted = extract_features(url)
    
    # Display whitelist status
    domain = urlparse(url).netloc.lower()
    print(f"Domain: {domain}")
    print(f"Whitelisted: {'✅ YES' if is_whitelisted else '❌ NO'}")
    
    # Make prediction
    if is_whitelisted:
        prediction = 0
        result = "Safe / Legitimate (Whitelisted)"
        print(f"Result: {result}")
        print(f"Note: Skipped ML prediction (trusted domain)")
    else:
        prediction = model.predict(features)[0]
        result = "🚨 Unsafe / Phishing" if prediction == 1 else "✅ Safe / Legitimate"
        print(f"Result: {result}")
    
    # Display key features
    print(f"\n📊 Key Feature Analysis:")
    print(f"   • URL Length: {int(features.iloc[0, 0])}")
    print(f"   • Domain Length: {int(features.iloc[0, 15])}")
    print(f"   • URL Entropy: {features.iloc[0, 39]:.2f}")
    print(f"   • Domain Entropy: {features.iloc[0, 40]:.2f}")
    print(f"   • Is IP Address: {'Yes' if features.iloc[0, 18] else 'No'}")
    print(f"   • Has Sensitive Keywords: {'Yes' if features.iloc[0, 30] else 'No'}")
    print(f"   • Subdomain Count: {int(features.iloc[0, 23])}")
    print(f"   • Special Characters: {int(features.iloc[0, 4])}")
    
    return prediction


def run_comprehensive_test(model):
    """Run tests on a comprehensive set of URLs."""
    
    # Test URLs categorized by type
    test_cases = {
        "✅ LEGITIMATE URLS (Whitelisted)": [
            "https://www.google.com",
            "https://github.com/torvalds/linux",
            "https://www.amazon.in/products/electronics",
            "https://stackoverflow.com/questions/12345"
        ],
        
        "✅ LEGITIMATE URLS (Non-Whitelisted)": [
            "https://www.wikipedia.org/wiki/Machine_Learning",
            "https://docs.python.org/3/library/",
        ],
        
        "🚨 PHISHING URLS (IP-Based)": [
            "http://192.168.1.1/secure-login.php",
            "https://172.16.0.1/bank-verify/index.html",
        ],
        
        "🚨 PHISHING URLS (High Entropy/Random)": [
            "https://secure-verify-account-banking-2024.xyz/confirm",
            "http://amaz0n-login-secure-update.com/verify",
            "https://g00gle-acc0unt-verification.net/login",
        ],
        
        "🚨 PHISHING URLS (Suspicious Keywords)": [
            "https://paypal-security-update.com/login",
            "http://secure-bank-verify-account.org/update",
            "https://amazon-billing-update-required.com/confirm",
        ]
    }
    
    print("\n" + "="*70)
    print("🛡️  PHISHGUARD AI - COMPREHENSIVE URL TESTING SUITE")
    print("="*70)
    
    total_tests = 0
    safe_count = 0
    phishing_count = 0
    
    for category, urls in test_cases.items():
        print(f"\n\n{category}")
        print("-" * 70)
        
        for url in urls:
            total_tests += 1
            prediction = test_single_url(url, model)
            
            if prediction == 0:
                safe_count += 1
            else:
                phishing_count += 1
    
    # Summary
    print(f"\n\n{'='*70}")
    print("📈 TEST SUMMARY")
    print(f"{'='*70}")
    print(f"Total URLs Tested: {total_tests}")
    print(f"✅ Classified as Safe: {safe_count}")
    print(f"🚨 Classified as Phishing: {phishing_count}")
    print(f"{'='*70}\n")


def display_whitelist():
    """Display the current whitelist."""
    print("\n📋 CURRENT WHITELIST:")
    print("-" * 70)
    for i, domain in enumerate(WHITELIST, 1):
        print(f"   {i:2d}. {domain}")
    print()


def main():
    """Main execution function."""
    print("\n" + "🛡️ "*20)
    print("   PHISHGUARD AI - URL TESTING SUITE")
    print("🛡️ "*20 + "\n")
    
    # Load model
    model = load_model()
    if model is None:
        return
    
    # Display whitelist
    display_whitelist()
    
    # Run comprehensive tests
    run_comprehensive_test(model)
    
    print("\n✅ Testing complete! All URLs analyzed successfully.\n")
    print("💡 TIP: You can modify the test_cases dictionary in this script")
    print("   to test your own custom URLs.\n")


if __name__ == "__main__":
    main()
