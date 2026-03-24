"""
WhiteList Testing Script
========================
Tests the whitelist functionality to ensure educational domains
and the college website are properly recognized as safe.
"""

import pickle
from feature_extraction import extract_features, WHITELIST, EDUCATIONAL_TLDS

# Load the model
with open('Phishing_model.pki', 'rb') as file:
    model = pickle.load(file)

# Test URLs
test_cases = [
    # College website - MUST be safe
    ("https://gcedpi.edu.in/", True, "College Homepage"),
    ("https://gcedpi.edu.in/departments/computer", True, "College Department Page"),
    
    # Other educational institutions
    ("https://mit.edu/", True, "MIT (Educational)"),
    ("https://iitb.ac.in/", True, "IIT Bombay (Educational)"),
    ("https://ox.ac.uk/", True, "Oxford University (Educational)"),
    
    # Known safe domains
    ("https://www.google.com", True, "Google"),
    ("https://github.com/", True, "GitHub"),
    
    # Known phishing URLs - MUST be detected
    ("http://192.168.1.1/secure-login.php", False, "IP-based phishing"),
    ("https://secure-bank-verify.xyz/login", False, "Fake banking site"),
    ("http://paypal-security-update.com/verify", False, "Fake PayPal"),
    
    # Negative tests for whitelist (must NOT be whitelisted)
    ("https://phishing-google.com", False, "Partial match (should FAIL whitelist)"),
    ("http://fake-gcedpi.edu.in.xyz/", False, "Fake college subdomain (should FAIL whitelist)"),
]

print("=" * 80)
print("PHISHGUARD AI - WHITELIST VERIFICATION TEST")
print("=" * 80)
print()

passed = 0
failed = 0
results = []

for url, expected_safe, description in test_cases:
    features, whitelisted = extract_features(url)
    
    # Get prediction
    if whitelisted:
        is_safe = True
        reason = "Whitelisted"
    else:
        prediction = model.predict(features)[0]
        is_safe = (prediction == 0)
        reason = "ML Prediction"
    
    # Check if result matches expectation
    test_passed = (is_safe == expected_safe)
    
    if test_passed:
        passed += 1
        status = "[PASS]"
    else:
        failed += 1
        status = "[FAIL]"
    
    results.append({
        'status': status,
        'description': description,
        'url': url,
        'expected': 'Safe' if expected_safe else 'Phishing',
        'actual': 'Safe' if is_safe else 'Phishing',
        'whitelisted': whitelisted,
        'reason': reason
    })
    
    print(f"{status} | {description}")
    print(f"   URL: {url}")
    print(f"   Expected: {results[-1]['expected']} | Got: {results[-1]['actual']} ({reason})")
    if whitelisted:
        print(f"   ✓ Whitelisted: True")
    print()

print("=" * 80)
print("TEST SUMMARY")
print("=" * 80)
print(f"Total Tests: {len(test_cases)}")
print(f"[+] Passed: {passed}")
print(f"[-] Failed: {failed}")
print(f"Success Rate: {(passed/len(test_cases)*100):.1f}%")
print()

if failed == 0:
    print("*** ALL TESTS PASSED! Your college website is now recognized as safe. ***")
    print()
    print("READY FOR PRESENTATION:")
    print("  [OK] College website (gcedpi.edu.in) is whitelisted")
    print("  [OK] Educational domains (.edu, .edu.in, .ac.in) are recognized")
    print("  [OK] Phishing URLs are still detected correctly")
else:
    print("WARNING: Some tests failed. Please review the results above.")

print("=" * 80)
