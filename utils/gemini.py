import google.generativeai as genai

API_KEY = "AIzaSyCeze8iqyPE6h1xZBfjbpAfu0E3WE-OgoQ"
genai.configure(api_key=API_KEY)

def get_model():
    return genai.GenerativeModel("models/gemini-2.5-flash")
