# test_features.py
from features import extract_features
import pandas as pd

# Test with 3 URLs
test_urls = [
    "https://www.google.com",                          # legit
    "http://paypal-secure-login.xyz/verify/account",   # phishing
    "http://192.168.1.1/admin/login.php"               # suspicious
]

for url in test_urls:
    print(f"\nURL: {url}")
    print("-" * 50)
    features = extract_features(url)
    for key, value in features.items():
        print(f"  {key:25} = {value}")