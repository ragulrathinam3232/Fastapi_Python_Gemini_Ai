from fastapi import APIRouter, UploadFile, File, HTTPException
import json, re
from utils.pdf_reader import extract_text_from_pdf
from utils.gemini import get_model

router = APIRouter(prefix="/analyze", tags=["PDF Analyzer"])

@router.post("/pdf")
async def analyze_pdf(pdf: UploadFile = File(...)):
    if not pdf.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Upload PDF only")

    text = extract_text_from_pdf(await pdf.read())
    if not text:
        raise HTTPException(400, "No readable text in PDF")

    prompt = f"""
You are an expert e-learning advisor.
Analyze and return JSON only:

{{
  "recommendations": [],
  "study_advice": "",
  "improvement_tips": ""
}}

PDF CONTENT:
{text}
"""

    model = get_model()
    response = model.generate_content(prompt)

    match = re.search(r"\{.*\}", response.text, re.DOTALL)
    if not match:
        raise HTTPException(500, "Invalid Gemini response")

    return json.loads(match.group(0))
