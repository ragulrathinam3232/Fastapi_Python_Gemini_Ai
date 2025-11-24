import os
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from utils.gemini import get_model
from datetime import datetime

OUTPUT_TEXT_FILE = "transcript.txt"


router = APIRouter()
# ==============================
#   TRANSCRIPTION FUNCTION
# ==============================
def transcribe_video(video_bytes: bytes):
    try:
        model = get_model()
        response = model.generate_content(
            contents=[
                {
                    "role": "user",
                    "parts": [
                        {
                            "mime_type": "video/mp4",
                            "data": video_bytes,
                        },
                        {
                            "text": """
You are a transcription AI.

RULES:
- Transcribe every spoken word exactly.
- Translate to English only if needed.
- No summaries.
- No bullet points.
- No analysis.
- give Eductional Notes
- Output CLEAN transcript only.
"""
                        }
                    ],
                }
            ],
            request_options={"timeout":200}  # prevent long hangs
        )

        return response.text

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



# ==============================
#   API ENDPOINT
# ==============================
@router.post("/video/transcribe")
async def transcribe_endpoint(file: UploadFile = File(...)):
    if not file.filename.lower().endswith((".mp4", ".mov", ".mkv")):
        raise HTTPException(status_code=400, detail="Only video files allowed")

    video_bytes = await file.read()

    transcript = transcribe_video(video_bytes)

    timestamp = datetime.now().isoformat()

    with open(OUTPUT_TEXT_FILE, "w", encoding="utf-8") as f:
        f.write(transcript)


    return {
    "transcript": transcript,
    "currenttime":timestamp
    }

# import os
# from fastapi import APIRouter, UploadFile, File, HTTPException
# import google.generativeai as genai
# from utils.gemini import get_model

# router = APIRouter(prefix="/transcripts", tags=["Transcript Generation AI"])

# OUTPUT_TEXT_FILE = "transcript.txt"




# def build_prompt():
#     return """
# You are an AI that analyzes a video.

# If NOT educational:
# - Transcribe exactly, no summary.

# If educational:
# - Produce clear study notes + topics + definitions.

# """


# def transcribe_video_with_gemini(video_bytes: bytes, mime_type: str):
#     try:
#         model = get_model()

#         response = model.generate_content(
#             contents=[
#                 {"mime_type": mime_type, "data": video_bytes},
#                 build_prompt()
#             ]
#         )
#         return response.text

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Gemini Error: {str(e)}")


# @router.post("/transcribe")
# async def transcribe_video(file: UploadFile = File(...)):

#     if file.content_type not in ["video/mp4", "video/mkv", "video/webm"]:
#         raise HTTPException(status_code=400, detail="Invalid video format.")

#     video_bytes = await file.read()

#     transcript = transcribe_video_with_gemini(
#         video_bytes=video_bytes,
#         mime_type=file.content_type
#     )

#     with open(OUTPUT_TEXT_FILE, "w", encoding="utf-8") as f:
#         f.write(transcript)

#     return {
#         "message": "Transcription successful",
#         "transcript": transcript,
#         "saved_file": OUTPUT_TEXT_FILE
#     }
