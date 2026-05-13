# features.py
import re
from urllib.parse import urlparse
import tldextract

def extract_features(url):
    features = {}

    try:
        parsed = urlparse(url)
        ext = tldextract.extract(url)
        domain = ext.domain
        subdomain = ext.subdomain
        path = parsed.path

        # ── Length Features ──────────────────────────
        features['url_length']        = len(url)
        features['domain_length']     = len(domain)
        features['path_length']       = len(path)
        features['subdomain_length']  = len(subdomain)

        # ── Character Count Features ─────────────────
        features['num_dots']          = url.count('.')
        features['num_hyphens']       = url.count('-')
        features['num_slashes']       = url.count('/')
        features['num_at']            = url.count('@')
        features['num_digits']        = sum(c.isdigit() for c in url)
        features['num_special']       = len(re.findall(r'[!$%^&*#~]', url))
        features['num_params']        = url.count('?')
        features['num_equals']        = url.count('=')
        features['num_ampersand']     = url.count('&')

        # ── Suspicious Pattern Features ───────────────
        features['has_ip'] = 1 if re.match(
            r'(\d{1,3}\.){3}\d{1,3}', parsed.netloc
        ) else 0

        features['has_https']         = 1 if parsed.scheme == 'https' else 0
        features['has_www']           = 1 if 'www' in subdomain else 0
        features['has_at_symbol']     = 1 if '@' in url else 0
        features['has_double_slash']  = 1 if '//' in path else 0
        features['has_port']          = 1 if ':' in parsed.netloc else 0

        # ── Subdomain Features ────────────────────────
        features['num_subdomains'] = (
            len(subdomain.split('.')) if subdomain else 0
        )

        # ── Suspicious Words ──────────────────────────
        suspicious = [
            'login', 'verify', 'bank', 'secure', 'update',
            'account', 'confirm', 'password', 'paypal', 'signin',
            'ebay', 'amazon', 'apple', 'microsoft', 'support',
            'free', 'lucky', 'bonus', 'click', 'winner'
        ]
        features['suspicious_words'] = sum(
            1 for w in suspicious if w in url.lower()
        )

        # ── Domain Features ───────────────────────────
        features['is_shortened'] = 1 if domain in [
            'bit', 'tinyurl', 't', 'goo', 'ow', 'is', 'buff'
        ] else 0

        features['digit_ratio'] = (
            sum(c.isdigit() for c in domain) / len(domain)
            if len(domain) > 0 else 0
        )

        features['consonant_ratio'] = (
            len(re.findall(r'[bcdfghjklmnpqrstvwxyz]',
                domain.lower())) / len(domain)
            if len(domain) > 0 else 0
        )

    except Exception:
        # Return all zeros if URL parsing fails
        features = {k: 0 for k in [
            'url_length', 'domain_length', 'path_length',
            'subdomain_length', 'num_dots', 'num_hyphens',
            'num_slashes', 'num_at', 'num_digits', 'num_special',
            'num_params', 'num_equals', 'num_ampersand', 'has_ip',
            'has_https', 'has_www', 'has_at_symbol',
            'has_double_slash', 'has_port', 'num_subdomains',
            'suspicious_words', 'is_shortened', 'digit_ratio',
            'consonant_ratio'
        ]}

    return features