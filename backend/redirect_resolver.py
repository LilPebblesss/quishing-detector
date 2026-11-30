import ipaddress
import socket
from urllib.parse import urlparse

import requests

REQUEST_TIMEOUT = 2
MAX_HOPS = 5
KNOWN_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
    "buff.ly", "rebrand.ly", "cutt.ly", "shorturl.at", "rb.gy",
    "tiny.cc", "lnkd.in", "s.id", "v.gd",
}
HEADERS = {"User-Agent": "QuishingDetector/1.0"}


def _is_public_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
    except Exception:
        return False
    if parsed.scheme not in ("http", "https"):
        return False
    host = parsed.hostname
    if not host:
        return False
    try:
        infos = socket.getaddrinfo(host, None)
    except Exception:
        return False
    for info in infos:
        ip = info[4][0]
        try:
            addr = ipaddress.ip_address(ip)
        except ValueError:
            return False
        if addr.is_private or addr.is_loopback or addr.is_link_local or addr.is_reserved or addr.is_multicast:
            return False
    return True


def resolve_redirects(url: str) -> dict:
    result = {
        "original_url": url,
        "hops": [],
        "final_url": url,
        "hop_count": 0,
        "used_shortener": False,
        "error": None,
    }
    if not _is_public_url(url):
        result["error"] = "Invalid or non-public URL."
        return result
    result["used_shortener"] = _is_shortener(url)
    current_url = url
    visited = set()
    try:
        for _ in range(MAX_HOPS):
            if current_url in visited:
                result["error"] = "A redirect loop was detected."
                break
            visited.add(current_url)
            response = requests.get(
                current_url, headers=HEADERS, timeout=REQUEST_TIMEOUT,
                allow_redirects=False, stream=True,
            )
            response.close()
            result["hops"].append({"url": current_url, "status_code": response.status_code})
            if response.is_redirect or response.status_code in (301, 302, 303, 307, 308):
                location = response.headers.get("Location")
                if not location:
                    break
                next_url = requests.compat.urljoin(current_url, location)
                if not _is_public_url(next_url):
                    result["error"] = "Redirect to non-public destination blocked."
                    break
                current_url = next_url
            else:
                break
        result["final_url"] = current_url
        result["hop_count"] = max(len(result["hops"]) - 1, 0)
    except requests.exceptions.Timeout:
        result["error"] = "The request timed out while connecting to the URL."
        result["final_url"] = current_url
    except requests.exceptions.SSLError:
        result["error"] = "SSL error."
        result["final_url"] = current_url
    except requests.exceptions.ConnectionError:
        result["error"] = "Failed to connect to the target server."
        result["final_url"] = current_url
    except requests.exceptions.RequestException as exc:
        result["error"] = f"Request error: {str(exc)}"
        result["final_url"] = current_url
    return result


def _is_shortener(url: str) -> bool:
    try:
        from urllib.parse import urlparse
        netloc = urlparse(url).netloc.lower().replace("www.", "")
        return netloc in KNOWN_SHORTENERS
    except Exception:
        return False
