from fastapi import APIRouter
from pydantic import BaseModel
from utils.gemini import get_model

router = APIRouter(prefix="/faq", tags=["FAQ Chatbot"])

faq_data = {
    "What courses are available?": "We offer courses in Web Development, Data Science, AI, and Digital Marketing.",
    "How to register for a course?": "Create an account on our website and click Enroll.",
    "How to reset password?": "Click Forgot Password on login page.",
    "Is mobile supported?": "Yes, Android and iOS supported.",
}

faq_context = "\n".join([f"Q: {q}\nA: {a}" for q, a in faq_data.items()])

class FAQRequest(BaseModel):
    question: str


@router.post("/")
async def faq_chat(request: FAQRequest):
    prompt = f"""
You are an E-Learning FAQ chatbot.
Use the FAQ data below to answer clearly.

FAQ:
{faq_context}

User Question: {request.question}
"""

    model = get_model()
    reply = model.generate_content(prompt)

    return {"response": reply.text}
