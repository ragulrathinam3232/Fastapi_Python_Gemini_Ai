import re
import json
from utils.gemini import get_model
from fastapi import APIRouter
from pydantic import BaseModel
import requests

router = APIRouter(prefix="/quiz_ai", tags=["Quiz Generation AI"])

URL = "http://127.0.0.1:5000"

class QuizRequest(BaseModel):
    topic: str
    num_questions: int = 5
    difficulty: str = "medium"
    q_type: str = "multiple_choice"


def extract_json(text):
    """Extract the first valid JSON block from AI output."""
    match = re.search(r'\{.*\}', text, flags=re.DOTALL)
    if match:
        return json.loads(match.group())
    else:
        raise ValueError("No JSON found in AI response")

@router.post("/")
def generate_quiz(data: QuizRequest):

    prompt = f"""
You are an API. Respond ONLY with valid JSON. 
NO markdown, NO extra text, NO explanations.

Generate exactly {data.num_questions} {data.q_type.replace('_',' ')} 
questions about "{data.topic}" with difficulty "{data.difficulty}".

The required format is:

{{
  "topic": "{data.topic}",
  "difficulty": "{data.difficulty}",
  "q_type": "{data.q_type}",
  "questions": [
    {{
      "id": 1,
      "question": "text",
      "options": ["A", "B", "C", "D"],
      "explanation": "One sentence explanation."
    }}
  ]
}}
"""

    model = get_model()
    ai_response = model.generate_content(prompt)

    # SAFELY extract JSON
    try:
        quiz_json = extract_json(ai_response.text)
    except Exception as e:
        return {"error": "Gemini output invalid JSON", "ai_output": ai_response.text}

    # SEND to Node.js backend
    try:
        response = requests.post(
            f'{URL}/api/save-quiz',
            json=quiz_json
        )
        node_reply = response.json()
    except Exception as e:
        node_reply = {"error": str(e)}

    return {
        "quiz": quiz_json,
        "node_status": node_reply
    }
