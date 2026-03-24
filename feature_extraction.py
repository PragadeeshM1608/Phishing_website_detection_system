"""
PhishGuard AI - URL Feature Extraction Module
==============================================

This module extracts 43 lexical and structural features from URLs
to detect phishing attempts using machine learning.

Features extracted:
- URL length and structure metrics
- Special character counts
- Domain analysis (IP detection, subdomain depth)
- Entropy calculations (Shannon entropy)
- Sensitive keyword detection
- URL existence/domain resolution check
"""

import re
import math
import socket
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import numpy as np


# Whitelist of trusted domains to prevent false positives
WHITELIST = [
    # Major Tech Platforms
    'google.com', 'google.co.in', 'youtube.com', 'facebook.com',
    'amazon.in', 'amazon.com', 'microsoft.com', 'github.com',
    'linkedin.com', 'gmail.com', 'stackoverflow.com', 'twitter.com',
    'instagram.com', 'reddit.com', 'wikipedia.org', 'apple.com',
    
    # Educational Institutions
    'gcedpi.edu.in',  # Government College of Engineering, Dhule
]

# Educational domain patterns that should be trusted
EDUCATIONAL_TLDS = [
    '.edu', '.edu.in', '.ac.in', '.ac.uk', '.edu.au', 
    '.edu.cn', '.ac.jp', '.edu.sg', '.gov.in', '.gov'
]


def calculate_entropy(text):
    """
    Calculate Shannon entropy of a string.
    
    Higher entropy indicates more randomness, which is common in
    phishing URLs that use domain generation algorithms (DGA).
    
    Args:
        text (str): Input string to analyze
        
    Returns:
        float: Shannon entropy value
    """
    if not text:
        return 0
    
    probabilities = [text.count(c) / len(text) for c in set(text)]
    return -sum(p * math.log2(p) for p in probabilities)


def check_url_existence(url):
    """
    Check if a URL's domain exists by attempting to resolve its IP address.
    
    Args:
        url (str): The URL to check
        
    Returns:
        tuple: (bool, str) - (exists, error_message)
    """
    try:
        # Prepend scheme if missing for parsing
        if not url.startswith(('http://', 'https://')):
            test_url = 'http://' + url
        else:
            test_url = url
            
        parsed = urlparse(test_url)
        domain = parsed.netloc
        
        if not domain:
            return False, "Invalid URL format"
            
        # Try to resolve the domain
        socket.gethostbyname(domain)
        return True, ""
    except socket.gaierror:
        return False, f"Domain '{domain}' does not exist or is unreachable"
    except Exception as e:
        return False, f"Error checking URL: {str(e)}"


def analyze_page_content(url):
    """
    Scrape the page content to identify suspicious HTML elements.
    
    Returns:
        dict: {
            "has_login_form": bool,
            "has_password_input": bool,
            "has_iframe": bool,
            "has_external_action": bool,
            "error": str (optional)
        }
    """
    results = {
        "has_login_form": False,
        "has_password_input": False,
        "has_iframe": False,
        "has_external_action": False
    }
    
    try:
        # 2-second timeout to prevent slowing down the scanner too much
        response = requests.get(url, timeout=2.0, headers={'User-Agent': 'Mozilla/5.0'})
        if response.status_code != 200:
            return results
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Check for password inputs
        if soup.find('input', {'type': 'password'}):
            results["has_password_input"] = True
            
        # Check for forms with external actions
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        
        for form in soup.find_all('form'):
            action = form.get('action', '')
            if action.startswith('http') and domain not in action:
                results["has_external_action"] = True
            if any(word in str(form).lower() for word in ['login', 'sign-in', 'authenticate']):
                results["has_login_form"] = True
                
        # Check for iframes
        if soup.find('iframe'):
            results["has_iframe"] = True
            
        return results
    except:
        return results


def get_domain_reputation(domain):
    """
    Hook for checking domain reputation against global blacklists.
    (e.g., Google Safe Browsing, PhishTank, VirusTotal)
    """
    # Placeholder for API integration
    # key = os.getenv("VIRUSTOTAL_API_KEY")
    return {"status": "unknown", "source": "None"}


def get_domain_age(domain):
    """
    Hook for checking domain registration age.
    """
    # In a real app, you'd use 'whois' library or a Whois API
    # For now, we return unknown
    return {"age_days": -1}


def extract_features(url):
    """
    Extract 43 features from a URL for phishing detection.
    
    Args:
        url (str): The URL to analyze
        
    Returns:
        tuple: (pandas DataFrame with 43 features, boolean indicating if whitelisted)
    """
    features = []
    
    # Normalize URL (ensure scheme exists for proper parsing)
    if not url.startswith(('http://', 'https://')):
        normalized_url = 'http://' + url
    else:
        normalized_url = url
        
    # Parse the URL into components
    parsed_url = urlparse(normalized_url)
    domain = parsed_url.netloc.lower()
    path = parsed_url.path
    
    # Use the normalized URL for feature extraction if needed, 
    # but the features should reflect the original input's characteristics where appropriate.
    # Actually, for lexical features, the original URL is better for counts, 
    # but for structure (domain vs path), the parsed version is essential.
    
    # Check if domain is whitelisted (exact match or proper subdomain match)
    is_whitelisted = any(domain == safe_domain or domain.endswith('.' + safe_domain) for safe_domain in WHITELIST)
    
    # Also whitelist educational domains (using ends-with pattern for TLDs)
    if not is_whitelisted:
        is_whitelisted = any(domain.endswith(edu_tld) for edu_tld in EDUCATIONAL_TLDS)
    
    # IP address detection regex pattern
    ip_pattern = r"(([0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5])\.){3}([0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5])"
    is_ip = 1 if re.search(ip_pattern, domain) else 0
    
    # ============================================================
    # FEATURE EXTRACTION (41 Features) - Matching Dataset Names
    # ============================================================
    
    # URL-Level Features (1-15)
    features.append(len(url))                                          # 1. url_length
    features.append(url.count('.'))                                    # 2. number_of_dots_in_url
    features.append(1 if re.search(r'(\d)\1', url) else 0)            # 3. having_repeated_digits_in_url
    features.append(len(re.findall(r'\d', url)))                      # 4. number_of_digits_in_url
    features.append(len(re.findall(r'[^a-zA-Z0-9]', url)))           # 5. number_of_special_char_in_url
    features.append(url.count('-'))                                    # 6. number_of_hyphens_in_url
    features.append(url.count('_'))                                    # 7. number_of_underline_in_url
    features.append(url.count('/'))                                    # 8. number_of_slash_in_url
    features.append(url.count('?'))                                    # 9. number_of_questionmark_in_url
    features.append(url.count('='))                                    # 10. number_of_equal_in_url
    features.append(url.count('@'))                                    # 11. number_of_at_in_url
    features.append(url.count('$'))                                    # 12. number_of_dollar_in_url
    features.append(url.count('!'))                                    # 13. number_of_exclamation_in_url
    features.append(url.count('#'))                                    # 14. number_of_hashtag_in_url
    features.append(url.count('%'))                                    # 15. number_of_percent_in_url
    
    # Domain-Level Features (16-23)
    features.append(len(domain))                                       # 16. domain_length
    features.append(domain.count('.'))                                 # 17. number_of_dots_in_domain
    features.append(domain.count('-'))                                 # 18. number_of_hyphens_in_domain
    features.append(1 if is_ip else 0)                                # 19. having_special_characters_in_domain (IP = special)
    features.append(len(re.findall(r'[^a-zA-Z0-9.-]', domain)))       # 20. number_of_special_characters_in_domain
    features.append(1 if is_ip or re.search(r'\d', domain) else 0)   # 21. having_digits_in_domain
    features.append(len(re.findall(r'\d', domain)))                   # 22. number_of_digits_in_domain
    features.append(1 if re.search(r'(\d)\1', domain) else 0)         # 23. having_repeated_digits_in_domain
    
    # Subdomain Features (24-34)
    subdomain_count = domain.count('.') - 1 if domain.count('.') > 1 else 0
    features.append(subdomain_count)                                   # 24. number_of_subdomains
    features.append(1 if domain.count('.') > 2 else 0)                # 25. having_dot_in_subdomain
    features.append(1 if '-' in domain.split('.')[0] else 0)          # 26. having_hyphen_in_subdomain
    features.append(len(domain.split('.')[0]))                        # 27. average_subdomain_length
    features.append(domain.count('.'))                                 # 28. average_number_of_dots_in_subdomain
    features.append(domain.count('-'))                                 # 29. average_number_of_hyphens_in_subdomain
    features.append(url.count('//') - 1 if url.count('//') > 1 else 0)  # 30. having_special_characters_in_subdomain
    features.append(1 if any(w in url.lower() for w in ['login', 'bank', 'secure', 'verify', 'account', 'update', 'confirm', 'signin', 'wp-admin', 'ebayisapi', 'paypal']) else 0)  # 31. number_of_special_characters_in_subdomain
    features.append(1 if re.search(r'\d', domain.split('.')[0]) else 0)  # 32. having_digits_in_subdomain
    features.append(0)                                                 # 33. number_of_digits_in_subdomain (padding)
    features.append(0)                                                 # 34. having_repeated_digits_in_subdomain (padding)
    
    # Path and Query Features (35-39)
    features.append(1 if path else 0)                                  # 35. having_path
    features.append(len(path))                                         # 36. path_length
    features.append(1 if parsed_url.query else 0)                     # 37. having_query
    features.append(1 if parsed_url.fragment else 0)                  # 38. having_fragment
    features.append(1 if '#' in url else 0)                           # 39. having_anchor
    
    # Entropy Features (40-41)
    features.append(calculate_entropy(url))                            # 40. entropy_of_url
    features.append(calculate_entropy(domain))                         # 41. entropy_of_domain

    # NEW FEATURES (42-43) - Addressing User Request
    features.append(1 if parsed_url.scheme == 'https' else 0)          # 42. has_https
    features.append(1 if is_whitelisted else 0)                         # 43. is_trusted_domain
    
    # Column names matching the dataset
    feature_names = [
        'url_length', 'number_of_dots_in_url', 'having_repeated_digits_in_url',
        'number_of_digits_in_url', 'number_of_special_char_in_url', 'number_of_hyphens_in_url',
        'number_of_underline_in_url', 'number_of_slash_in_url', 'number_of_questionmark_in_url',
        'number_of_equal_in_url', 'number_of_at_in_url', 'number_of_dollar_in_url',
        'number_of_exclamation_in_url', 'number_of_hashtag_in_url', 'number_of_percent_in_url',
        'domain_length', 'number_of_dots_in_domain', 'number_of_hyphens_in_domain',
        'having_special_characters_in_domain', 'number_of_special_characters_in_domain',
        'having_digits_in_domain', 'number_of_digits_in_domain', 'having_repeated_digits_in_domain',
        'number_of_subdomains', 'having_dot_in_subdomain', 'having_hyphen_in_subdomain',
        'average_subdomain_length', 'average_number_of_dots_in_subdomain',
        'average_number_of_hyphens_in_subdomain', 'having_special_characters_in_subdomain',
        'number_of_special_characters_in_subdomain', 'having_digits_in_subdomain',
        'number_of_digits_in_subdomain', 'having_repeated_digits_in_subdomain',
        'having_path', 'path_length', 'having_query', 'having_fragment', 'having_anchor',
        'entropy_of_url', 'entropy_of_domain',
        'has_https', 'is_trusted_domain'
    ]
    
    # Import pandas for DataFrame creation
    import pandas as pd
    
    # Convert to pandas DataFrame with proper column names
    df = pd.DataFrame([features], columns=feature_names)
    
    return df, is_whitelisted


def get_feature_names():
    """
    Returns a list of descriptive names for all 43 features.
    Useful for debugging and feature importance analysis.
    """
    return [
        'url_length', 'url_dots', 'url_repeated_digits', 'url_digit_count', 'url_special_chars',
        'url_hyphen_count', 'url_underscore_count', 'url_slash_count', 'url_question_count',
        'url_equals_count', 'url_at_count', 'url_dollar_count', 'url_exclamation_count',
        'url_hash_count', 'url_percent_count', 'domain_length', 'domain_dots', 'domain_hyphens',
        'is_ip_address', 'domain_special_chars', 'domain_has_digits_or_ip', 'domain_digit_count',
        'domain_repeated_digits', 'subdomain_count', 'has_multiple_subdomains', 'hyphen_in_subdomain',
        'subdomain_length', 'domain_dots_duplicate', 'domain_hyphens_duplicate', 'multiple_slashes',
        'sensitive_keywords', 'digits_in_first_subdomain', 'padding_1', 'padding_2', 'has_path',
        'path_length', 'has_query', 'has_fragment', 'contains_hash', 'url_entropy', 'domain_entropy',
        'has_https', 'is_trusted'
    ]


if __name__ == "__main__":
    # Example usage and testing
    test_urls = [
        "https://www.google.com",
        "http://192.168.1.1/secure-login.php",
        "https://secure-verify-account-amazon-login.xyz/update",
        "https://github.com/user/repo"
    ]
    
    print("=" * 70)
    print("PhishGuard AI - Feature Extraction Test")
    print("=" * 70)
    
    for url in test_urls:
        features, whitelisted = extract_features(url)
        print(f"\nURL: {url}")
        print(f"Whitelisted: {whitelisted}")
        print(f"Features shape: {features.shape}")
        print(f"URL Entropy: {features.iloc[0]['entropy_of_url']:.2f}")
        print(f"Domain Entropy: {features.iloc[0]['entropy_of_domain']:.2f}")
        print(f"Has HTTPS: {bool(features.iloc[0]['has_https'])}")
        print(f"Is Trusted: {bool(features.iloc[0]['is_trusted_domain'])}")
        print(f"Has sensitive keywords: {bool(features.iloc[0]['number_of_special_characters_in_subdomain'])}")
