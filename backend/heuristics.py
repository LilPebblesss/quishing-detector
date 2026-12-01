import ipaddress
import re
from urllib.parse import urlparse

import Levenshtein
import tldextract

from redirect_resolver import KNOWN_SHORTENERS

WEIGHT_REDIRECT_CHAIN = 20
WEIGHT_SHORTENER = 12
WEIGHT_IP_ADDRESS = 30  # беше 25 - при праг "> 25" IP адрес сам по себе излизаше SAFE
WEIGHT_NO_HTTPS = 12
WEIGHT_TYPOSQUATTING = 30
WEIGHT_SUSPICIOUS_KEYWORDS = 20
WEIGHT_DEEP_SUBDOMAIN = 15
CLASSIFICATION_THRESHOLD = 25

POPULAR_DOMAINS = [
    "google.com", "facebook.com", "instagram.com", "apple.com",
    "microsoft.com", "amazon.com", "paypal.com", "netflix.com",
    "outlook.com", "gmail.com", "dropbox.com", "linkedin.com",
]

SUSPICIOUS_KEYWORDS = [
    "login", "verify", "secure", "update", "confirm",
    "wallet", "reset-password", "signin", "account",
    "banking", "password", "authenticate",
]


def analyze(url: str, hop_count: int, used_shortener: bool = False) -> dict:
    """
    url            - URL за анализ (обикновено финалният след редиректите)
    hop_count      - брой редиректи
    used_shortener - дали ОРИГИНАЛНИЯТ URL е бил шортнър (идва от resolver-а;
                     след разгръщането финалният хост вече не е шортнър)
    """
    parsed = urlparse(url)
    hostname = (parsed.hostname or "").lower()
    score = 0
    features = []
    details = {}

    chain_points = min(max(hop_count, 0) * 6, WEIGHT_REDIRECT_CHAIN)
    if chain_points:
        score += chain_points
        features.append(f"Redirect chain ({hop_count} steps)")
    details["redirect_chain_points"] = chain_points

    shortener = used_shortener or hostname.removeprefix("www.") in KNOWN_SHORTENERS
    if shortener:
        score += WEIGHT_SHORTENER
        features.append("URL shortener used")
    details["used_shortener"] = shortener

    is_ip = _is_ip_address(hostname)
    if is_ip:
        score += WEIGHT_IP_ADDRESS
        features.append("IP address instead of domain name")
    details["is_ip_address"] = is_ip

    no_https = parsed.scheme.lower() != "https"
    if no_https:
        score += WEIGHT_NO_HTTPS
        features.append("Lack of HTTPS connection")
    details["no_https"] = no_https

    typo, distance, reason = _check_typosquatting(hostname)
    if typo:
        score += WEIGHT_TYPOSQUATTING
        features.append(f"Possible typosquatting: {typo}")
    details["typosquatting_target"] = typo
    details["typosquatting_distance"] = distance
    details["typosquatting_reason"] = reason

    host_words = [word for word in SUSPICIOUS_KEYWORDS if word in hostname]
    path_words = [
        word for word in SUSPICIOUS_KEYWORDS
        if word in f"{parsed.path}?{parsed.query}".lower()
    ]
    keyword_points = min(len(host_words) * 6 + len(path_words) * 4,
                         WEIGHT_SUSPICIOUS_KEYWORDS)
    if keyword_points:
        score += keyword_points
        features.append(
            f"Suspicious keywords: {', '.join(sorted(set(host_words + path_words)))}"
        )
    details["suspicious_keywords"] = sorted(set(host_words + path_words))
    details["keyword_points"] = keyword_points

    extracted = tldextract.extract(hostname)
    depth = len(extracted.subdomain.split(".")) if extracted.subdomain else 0
    deep = depth >= 3
    if deep:
        score += WEIGHT_DEEP_SUBDOMAIN
        features.append(f"Excessive subdomain depth ({depth})")
    details["subdomain_depth"] = depth

    independent_flags = sum([
        chain_points > 0, shortener, is_ip, no_https,
        bool(typo), keyword_points > 0, deep,
    ])
    bonus = 10 if independent_flags >= 4 else 5 if independent_flags >= 2 else 0
    score += bonus
    details["combination_bonus"] = bonus
    details["triggered_feature_count"] = independent_flags

    return {
        "score": min(score, 100),
        "triggered_features": features,
        "details": details,
    }


def _is_ip_address(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _check_typosquatting(hostname: str):
    if not hostname:
        return None, None, None

    hostname = hostname.lower().strip(".")
    extracted = tldextract.extract(hostname)

    if extracted.suffix:
        domain_label = extracted.domain.lower()
    else:
        domain_label = hostname.split(".")[0]

    for popular in POPULAR_DOMAINS:
        brand = popular.split(".")[0]

        if hostname == popular:
            continue

        distance = Levenshtein.distance(domain_label, brand)

        if domain_label != brand and distance <= 2:
            return popular, distance, "Similar registered domain name"

    return None, None, None


def classify(score: int, threshold: int = CLASSIFICATION_THRESHOLD) -> str:
    return "DANGEROUS" if score > threshold else "SAFE"
