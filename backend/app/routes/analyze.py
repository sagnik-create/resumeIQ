from fastapi import APIRouter, UploadFile, File, Form, HTTPException
import tempfile, os

from app.services.pdf_parser import extract_text_from_pdf
from app.services.matcher import compute_match_score, extract_keywords

router = APIRouter()

@router.post("/analyze")
async def analyze_resume(file: UploadFile = File(...), jd_text: str = Form(...)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    resume_text = extract_text_from_pdf(tmp_path)
    os.remove(tmp_path)

    # ✅ VALIDATION FIRST (before TF-IDF touches anything)
    if not resume_text or not resume_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from resume PDF. Try a text-based PDF (not scanned images).")

    if not jd_text or not jd_text.strip():
        raise HTTPException(status_code=400, detail="Job description is empty.")

    print("Resume text:", repr(resume_text[:200]))
    print("JD text:", repr(jd_text[:200]))

    score = compute_match_score(resume_text, jd_text)
    resume_keywords = set(extract_keywords(resume_text, top_k=30))
    jd_keywords = set(extract_keywords(jd_text, top_k=30))

    matched = list(resume_keywords & jd_keywords)
    missing = list(jd_keywords - resume_keywords)

    return {
        "ats_score": score,
        "matched_skills": matched[:15],
        "missing_skills": missing[:15],
    }
