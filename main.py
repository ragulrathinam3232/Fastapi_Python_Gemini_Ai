from fastapi import FastAPI
from routers.student import router as student_router
from routers.faq_chatbot import router as faq_router
from routers.pdf_ats import router as ats_router
from routers.quiz_ai import router as quiz_router
from routers.video import router as video_router

app = FastAPI(title="Unified E-Learning AI System")

app.include_router(student_router)
app.include_router(faq_router)
app.include_router(ats_router)
app.include_router(quiz_router)
app.include_router(video_router)
@app.get("/")
def home():
    return {"message": "Unified AI System Running Successfully!"}
