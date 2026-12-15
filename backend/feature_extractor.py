
import re
import ipaddress
from urllib.parse import urlsplit


SUSPICIOUS_WORDS = [
    "login", "verify", "account", "secure",
    "update", "banking", "signin", "password",
    "confirm", "wallet", "payment", "support"
]


def extract_url_features(url):

    original_url = str(url).strip()
    normalized_url = original_url

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", normalized_url):
        normalized_url = "http://" + normalized_url

    parsed = urlsplit(normalized_url)

    hostname = (parsed.hostname or "").lower()
    path = parsed.path.rstrip("/") or ""
    query = parsed.query or ""

    url_lower = original_url.lower()

    try:
        ipaddress.ip_address(hostname)
        is_ip = 1
    except ValueError:
        is_ip = 0

    letters = sum(c.isalpha() for c in original_url)
    digits = sum(c.isdigit() for c in original_url)
    special_chars = sum(not c.isalnum() for c in original_url)

    labels = hostname.split(".") if hostname else []

    try:
        has_port = int(parsed.port is not None)
    except ValueError:
        has_port = 0

    features = {
        "url_length": len(original_url),
        "hostname_length": len(hostname),
        "path_length": len(path),
        "query_length": len(query),

        "dot_count": original_url.count("."),
        "subdomain_count": max(0, len(labels) - 2),

        "hyphen_count": original_url.count("-"),
        "at_count": original_url.count("@"),
        "question_count": original_url.count("?"),
        "equal_count": original_url.count("="),
        "ampersand_count": original_url.count("&"),
        "percent_count": original_url.count("%"),

        "digit_count": digits,
        "digit_ratio": digits / max(len(original_url), 1),

        "letter_count": letters,
        "letter_ratio": letters / max(len(original_url), 1),

        "special_count": special_chars,
        "special_ratio": special_chars / max(len(original_url), 1),

        "is_https": int(parsed.scheme.lower() == "https"),
        "is_ip_address": is_ip,
        "has_punycode": int("xn--" in hostname),
        "has_port": has_port,

        "path_depth": len([p for p in path.split("/") if p]),
        "has_query": int(bool(query)),
        "has_fragment": int(bool(parsed.fragment)),

        "suspicious_word_count": sum(
            word in url_lower for word in SUSPICIOUS_WORDS
        )
    }

    return features
