from fastapi import APIRouter
from pydantic import BaseModel
import requests
import traceback
from utils.gemini import get_model

router = APIRouter(prefix="/chatbot", tags=["Student & Trainer Information analaysis"])

URL = "http://127.0.0.1:5000"

class ChatRequest(BaseModel):
    id: int
    question: str

def get_user(id: int):
    try:
        res = requests.get(f"{URL}/student-form/studentform/{id}", timeout=3)
        if res.status_code == 200:
            return res.json(), "student"
    except:
        pass

    try:
        res = requests.get(f"{URL}/admin/trainer/{id}", timeout=3)
        if res.status_code == 200:
            return res.json(), "trainer"
    except:
        pass

    return None, None


@router.post("/")
async def chatbot(data: ChatRequest):
    try:
        user, role = get_user(data.id)

        if not user:
            return {"error": "No matching Student or Trainer found"}

        prompt = f"""
Rules:
- Answer only using provided user data.
- If question is unrelated, politely redirect to E-Learning topics.

USER DATA:
{user}

QUESTION:
{data.question}
"""

        model = get_model()
        reply = model.generate_content(prompt)

        return {"response": reply.text}

    except Exception as e:
        traceback.print_exc()
        return {"error": str(e)}
