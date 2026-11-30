from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from qr_handler import QRDecodeError, decode_qr_from_bytes
from redirect_resolver import resolve_redirects

import heuristics
import virustotal_client


app = FastAPI(
    title="Quishing Detector API",
    description="Backend for the Quishing Detector project - analyzes URLs and QR codes for phishing risks.",
    version="1.0.0",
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

    if not (url.startswith("http://") or url.startswith("https://")):
        url = "http://" + url 

    return _run_full_analysis(url, offline=payload.offline)


@app.post("/analyze-qr")
async def analyze_qr(file: UploadFile = File(...), offline: bool = False):
   
    MAX_UPLOAD_BYTES = 5 * 1024 * 1024
    image_bytes = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(image_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Uploaded file is too large.")

    try:
        decoded_url = decode_qr_from_bytes(image_bytes)
    except QRDecodeError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    if not (decoded_url.startswith("http://") or decoded_url.startswith("https://")):
        raise HTTPException(
            status_code=422,
            detail=f"QR code does not contain a valid URL (content: '{decoded_url}').",
        )

    return _run_full_analysis(decoded_url, offline=offline)


def _run_full_analysis(url: str, offline: bool) -> dict:
   
    try:
        redirect_data = resolve_redirects(url)
        final_url = redirect_data["final_url"]

        heuristic_result = heuristics.analyze(final_url, redirect_data["hop_count"])

        if offline:
            vt_result = virustotal_client.offline_fallback("Offline mode - VirusTotal skipped by choice.")
        else:
            vt_result = virustotal_client.check_url(final_url)

       
        score = heuristic_result["score"]
        if vt_result.get("is_flagged"):
            score = min(score + 30, 100)

        verdict = heuristics.classify(score)

        return {
            "original_url": redirect_data["original_url"],
            "final_url": final_url,
            "redirect": redirect_data,
            "heuristics": {
                **heuristic_result,
                "score": score,
            },
            "virustotal": vt_result,
            "verdict": verdict,
        }
    except Exception as e:
   
        try:
            parsed = __import__('urllib.parse').urlparse(url)
            heuristic_result = heuristics.analyze(url, 0)
            score = heuristic_result["score"]
            verdict = heuristics.classify(score)
            return {
                "original_url": url,
                "final_url": url,
                "redirect": {"original_url": url, "hops": [], "final_url": url, "hop_count": 0, "used_shortener": False, "error": str(e)},
                "heuristics": {**heuristic_result, "score": score},
                "virustotal": virustotal_client.offline_fallback("Error during analysis - using heuristics only."),
                "verdict": verdict,
            }
        except Exception:
            raise HTTPException(status_code=500, detail="Analysis failed")
