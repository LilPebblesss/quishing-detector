import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import requests

REQUEST_TIMEOUT = 2
MAX_HOPS = 5

KNOWN_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly",
    "is.gd", "buff.ly", "rebrand.ly", "cutt.ly",
    "shorturl.at", "rb.gy", "tiny.cc", "lnkd.in",
    "s.id", "v.gd",
}

HEADERS = {"User-Agent": "QuishingDetector/1.0"}
REDIRECT_CODES = (301, 302, 303, 307, 308)


def _is_public_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return False
        parsed.port

        host = parsed.hostname
        try:
            addresses = [ipaddress.ip_address(host)]
        except ValueError:
            infos = socket.getaddrinfo(host, None)
            addresses = [
                ipaddress.ip_address(info[4][0])
                for info in infos
            ]

        if not addresses:
            return False

        return all(
            addr.is_global
            and not addr.is_multicast
            and not addr.is_reserved
            for addr in addresses
        )
    except (ValueError, OSError, socket.gaierror):
        return False


def resolve_redirects(url: str, active: bool = True) -> dict:
    """
    active=True  - следва редиректите с реални HTTP заявки.
    active=False - статичен режим: не се прави НИКАКВА мрежова заявка
                   (нито DNS, нито HTTP); връща само информация от самия URL.
    """
    result = {
        "original_url": url,
        "hops": [],
        "final_url": url,
        "hop_count": 0,
        "used_shortener": _is_shortener(url),
        "error": None,
    }

    if not active:
        result["note"] = "Active redirect resolution disabled (static analysis only)."
        return result

    if not _is_public_url(url):
        result["error"] = "Invalid or non-public URL."
        return result

    current_url = url
    visited = set()
    redirect_count = 0

    try:
        for _ in range(MAX_HOPS):
            if current_url in visited:
                result["error"] = "Redirect loop detected."
                break

            visited.add(current_url)

            response = requests.get(
                current_url,
                headers=HEADERS,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=False,
                stream=True,
            )

            status = response.status_code
            location = response.headers.get("Location")
            response.close()

            result["hops"].append({
                "url": current_url,
                "status_code": status,
            })

            if status not in REDIRECT_CODES or not location:
                break

            redirect_count += 1
            next_url = urljoin(current_url, location)

            if not _is_public_url(next_url):
                result["error"] = "Redirect to non-public destination blocked."
                break

            current_url = next_url
        else:
            result["error"] = "Maximum redirect limit reached."

        result["final_url"] = current_url
        result["hop_count"] = redirect_count

    except requests.exceptions.Timeout:
        result["error"] = "Connection timed out."
    except requests.exceptions.SSLError:
        result["error"] = "SSL error."
    except requests.exceptions.ConnectionError:
        result["error"] = "Failed to connect to target server."
    except requests.exceptions.RequestException as exc:
        result["error"] = f"Request error: {exc}"

    return result


def _is_shortener(url: str) -> bool:
    try:
        host = (urlparse(url).hostname or "").lower()
        return host.removeprefix("www.") in KNOWN_SHORTENERS
    except ValueError:
        return False
