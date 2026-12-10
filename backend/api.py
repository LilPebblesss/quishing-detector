import re
import ipaddress
from urllib.parse import urlparse

HOSTNAME_REGEX = re.compile(r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.[A-Za-z0-9-]{1,63}(?<!-))*$")

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import heuristics
import virustotal_client
from qr_handler import QRDecodeError, decode_qr_from_bytes
from redirect_resolver import resolve_redirects

app = FastAPI(
    title="Quishing Detector API",
    description="Backend for Quishing Detector.",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    url: str
    offline: bool = False


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "quishing-detector-backend"}


@app.post("/analyze")
def analyze_url(payload: AnalyzeRequest):
    url = payload.url.strip()
    if not url:
        raise HTTPException(status_code=400, detail="URL cannot be empty.")

    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    _validate_url(url)
    return _run_full_analysis(url, payload.offline)


@app.post("/analyze-qr")
async def analyze_qr(file: UploadFile = File(...), offline: bool = False):
    max_bytes = 5 * 1024 * 1024
    image_bytes = await file.read(max_bytes + 1)

    if len(image_bytes) > max_bytes:
        raise HTTPException(status_code=413, detail="Uploaded file is too large.")

    try:
        url = decode_qr_from_bytes(image_bytes)
    except QRDecodeError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=422, detail="QR code must contain an HTTP(S) URL.")

    _validate_url(url)
    return _run_full_analysis(url, offline)


def _validate_url(url: str):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise HTTPException(status_code=422, detail="Invalid HTTP(S) URL.")

    host = parsed.hostname
    # Must be a valid IP or match hostname pattern with at least one dot
    try:
        ipaddress.ip_address(host)
    except ValueError:
        if not HOSTNAME_REGEX.match(host) or "." not in host:
            raise HTTPException(status_code=422, detail="Invalid hostname.")

    try:
        parsed.port
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid URL port.")


def _run_full_analysis(url: str, offline: bool) -> dict:
   
    redirect_data = resolve_redirects(url, active=not offline)
    final_url = redirect_data.get("final_url") or url

    heuristic_result = heuristics.analyze(
        final_url,
        redirect_data.get("hop_count", 0),
        used_shortener=redirect_data.get("used_shortener", False),
    )
    heuristic_score = heuristic_result["score"]
    heuristic_verdict = heuristics.classify(heuristic_score)

    blocked = (
        redirect_data.get("error")
        and "non-public" in redirect_data["error"].lower()
    )

    if offline:
        vt_result = virustotal_client.offline_fallback(
            "VirusTotal skipped in offline mode."
        )
    elif blocked:
        vt_result = virustotal_client.offline_fallback(
            "VirusTotal skipped for a blocked non-public URL."
        )
    else:
        vt_result = virustotal_client.check_url(final_url)

    vt_status = vt_result.get("status", "unavailable")
    vt_verdict = None
    vt_points = 0

    if vt_status == "flagged":
        vt_verdict = "DANGEROUS"
        vt_points = 30
    elif vt_status == "clean":
        vt_verdict = "SAFE"
    # pending / no_report / unavailable -> 0 точки, без вердикт от VT

    combined_score = min(heuristic_score + vt_points, 100)
    combined_verdict = heuristics.classify(combined_score)

    return {
        "original_url": url,
        "final_url": final_url,
        "redirect": redirect_data,
        "heuristics": {
            **heuristic_result,
            "base_score": heuristic_score,
            "score": combined_score,
        },
        "heuristics_only": {
            "score": heuristic_score,
            "verdict": heuristic_verdict,
            "triggered_features": heuristic_result["triggered_features"],
        },
        "virustotal": vt_result,
        "analysis_modes": {
            "heuristics": heuristic_verdict,
            "virustotal": vt_verdict,
            "combined": combined_verdict,
        },
        "combined_score": combined_score,
        "verdict": combined_verdict,
    }
