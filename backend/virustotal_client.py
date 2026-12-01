
import base64
import os
import time

import requests
from dotenv import load_dotenv

VT_BASE_URL = "https://www.virustotal.com/api/v3/urls"
VT_ANALYSES_URL = "https://www.virustotal.com/api/v3/analyses"
REQUEST_TIMEOUT = 4
SUBMIT_TIMEOUT = 5
MAX_POLL_ATTEMPTS = 3
POLL_INTERVAL = 1.5

load_dotenv()
API_KEY = os.environ.get("VIRUSTOTAL_API_KEY", "")


def _result(stats: dict, note: str = "") -> dict:
    malicious = stats.get("malicious", 0)
    suspicious = stats.get("suspicious", 0)
    harmless = stats.get("harmless", 0)
    undetected = stats.get("undetected", 0)
    total = sum(stats.values())

    flagged = malicious > 0 or suspicious >= 3
    status = "flagged" if flagged else "clean"

    return {
        "malicious": malicious,
        "suspicious": suspicious,
        "harmless": harmless,
        "undetected": undetected,
        "total_engines": total,
        "is_flagged": flagged,
        "source": "virustotal",
        "status": status,
        "note": note,
    }


def check_url(url: str) -> dict:
    if not API_KEY:
        return offline_fallback("VirusTotal API key is missing.")

    headers = {"x-apikey": API_KEY}
    url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")

    try:
        response = requests.get(
            f"{VT_BASE_URL}/{url_id}",
            headers=headers,
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code == 404:
            return _submit_url(url, headers)

        if response.status_code in (401, 403, 429):
            return offline_fallback(
                f"VirusTotal access error: HTTP {response.status_code}"
            )

        response.raise_for_status()
        data = response.json()
        stats = (
            data.get("data", {})
            .get("attributes", {})
            .get("last_analysis_stats", {})
        )

        if not stats:
            return {
                **offline_fallback("VirusTotal report has no analysis statistics."),
                "status": "no_report",
            }

        return _result(stats, "Existing VirusTotal report")

    except requests.exceptions.RequestException as exc:
        return offline_fallback(f"VirusTotal connection error: {exc}")
    except (ValueError, KeyError, TypeError) as exc:
        return offline_fallback(f"Invalid VirusTotal response: {exc}")


def _submit_url(url: str, headers: dict) -> dict:
    try:
        response = requests.post(
            VT_BASE_URL,
            headers=headers,
            data={"url": url},
            timeout=SUBMIT_TIMEOUT,
        )

        if response.status_code == 404:
            return no_report("VirusTotal has no report for this URL.")

        if response.status_code in (401, 403, 429):
            return offline_fallback(
                f"VirusTotal submission error: HTTP {response.status_code}"
            )

        response.raise_for_status()
        analysis_id = response.json().get("data", {}).get("id")

        if not analysis_id:
            return offline_fallback("VirusTotal returned no analysis ID.")

        return _poll_analysis(analysis_id, headers)

    except requests.exceptions.RequestException as exc:
        return offline_fallback(f"VirusTotal submission error: {exc}")


def _poll_analysis(analysis_id: str, headers: dict) -> dict:
    for _ in range(MAX_POLL_ATTEMPTS):
        time.sleep(POLL_INTERVAL)
        try:
            response = requests.get(
                f"{VT_ANALYSES_URL}/{analysis_id}",
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            if response.status_code == 429:
                continue

            response.raise_for_status()
            data = response.json().get("data", {}).get("attributes", {})

            if data.get("status") == "completed":
                return _result(
                    data.get("stats", {}),
                    "URL submitted and analyzed by VirusTotal",
                )
        except requests.exceptions.RequestException:
            continue

    return {
        **no_report("VirusTotal analysis is still pending."),
        "status": "pending",
    }


def no_report(reason: str) -> dict:
    return {
        "malicious": 0,
        "suspicious": 0,
        "harmless": 0,
        "undetected": 0,
        "total_engines": 0,
        "is_flagged": False,
        "source": "virustotal",
        "status": "no_report",
        "note": reason,
    }


def offline_fallback(reason: str = "No access to VirusTotal.") -> dict:
    return {
        "malicious": 0,
        "suspicious": 0,
        "harmless": 0,
        "undetected": 0,
        "total_engines": 0,
        "is_flagged": False,
        "source": "offline_fallback",
        "status": "unavailable",
        "note": reason,
    }
