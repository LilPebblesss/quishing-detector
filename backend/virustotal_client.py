
import base64
import os
import time

import requests
from dotenv import load_dotenv

VT_BASE_URL = "https://www.virustotal.com/api/v3/urls"
VT_ANALYSES_URL = "https://www.virustotal.com/api/v3/analyses"
REQUEST_TIMEOUT = 3
SUBMIT_TIMEOUT = 5
MAX_POLL_ATTEMPTS = 1
POLL_INTERVAL = 1

                                                 
load_dotenv()

                                                                                 
API_KEY = os.environ.get("VIRUSTOTAL_API_KEY", "")


def check_url(url: str) -> dict:

    if not API_KEY:
        return offline_fallback("VIRUSTOTAL_API_KEY is missing — running in offline mode.")

    headers = {"x-apikey": API_KEY}

    try:
                                                                        
        url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")

                                           
        response = requests.get(
            f"{VT_BASE_URL}/{url_id}",
            headers=headers,
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code == 401:
            return offline_fallback("VirusTotal API key is invalid.")
        if response.status_code == 403:
            return offline_fallback("VirusTotal access forbidden.")
        if response.status_code == 429:
            return offline_fallback("VirusTotal rate limit reached.")
        if response.status_code >= 500:
            return offline_fallback("VirusTotal server error.")
                                                    
        if response.status_code == 404:
            pass

            submit_response = requests.post(
                VT_BASE_URL,
                headers=headers,
                data={"url": url},
                timeout=SUBMIT_TIMEOUT,
            )
            if submit_response.status_code == 404:
                return {
                    "malicious": 0,
                    "suspicious": 0,
                    "harmless": 0,
                    "undetected": 0,
                    "total_engines": 0,
                    "is_flagged": False,
                    "source": "virustotal",
                    "status": "No VirusTotal report found",
                }
            submit_response.raise_for_status()
            submit_data = submit_response.json()
            analysis_id = submit_data.get("data", {}).get("id")

            if not analysis_id:
                return offline_fallback("Failed to submit URL to VirusTotal for analysis.")

                                       
            for attempt in range(MAX_POLL_ATTEMPTS):
                time.sleep(POLL_INTERVAL)
                analysis_response = requests.get(
                    f"{VT_ANALYSES_URL}/{analysis_id}",
                    headers=headers,
                    timeout=REQUEST_TIMEOUT,
                )
                if analysis_response.status_code == 200:
                    analysis_data = analysis_response.json()
                    status = analysis_data.get("data", {}).get("attributes", {}).get("status")
                    if status == "completed":
                        stats = analysis_data.get("data", {}).get("attributes", {}).get("stats", {})
                        malicious = stats.get("malicious", 0)
                        suspicious = stats.get("suspicious", 0)
                        harmless = stats.get("harmless", 0)
                        undetected = stats.get("undetected", 0)
                        total = malicious + suspicious + harmless + undetected

                        return {
                            "malicious": malicious,
                            "suspicious": suspicious,
                            "harmless": harmless,
                            "undetected": undetected,
                            "total_engines": total,
                            "is_flagged": malicious > 0 or suspicious > 2,
                            "source": "virustotal",
                            "note": "URL submitted and analyzed by VirusTotal",
                        }
                elif analysis_response.status_code == 429:
                                               
                    time.sleep(POLL_INTERVAL * 2)
                    continue

            return offline_fallback("VirusTotal analysis timed out. Using heuristic results only.")

        response.raise_for_status()
        data = response.json()

        stats = (
            data.get("data", {})
            .get("attributes", {})
            .get("last_analysis_stats", {})
        )

        malicious = stats.get("malicious", 0)
        suspicious = stats.get("suspicious", 0)
        harmless = stats.get("harmless", 0)
        undetected = stats.get("undetected", 0)
        total = malicious + suspicious + harmless + undetected

        return {
            "malicious": malicious,
            "suspicious": suspicious,
            "harmless": harmless,
            "undetected": undetected,
            "total_engines": total,
            "is_flagged": malicious > 0 or suspicious > 2,
            "source": "virustotal",
        }

    except requests.exceptions.RequestException as exc:
        return offline_fallback(f"Error while connecting to VirusTotal: {str(exc)}")


def offline_fallback(reason: str = "No access to VirusTotal.") -> dict:

    return {
        "malicious": 0,
        "suspicious": 0,
        "harmless": 0,
        "undetected": 0,
        "total_engines": 0,
        "is_flagged": False,
        "source": "offline_fallback",
        "note": reason,
    }
