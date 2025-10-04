from fastapi import FastAPI, UploadFile, Form
from pydantic import BaseModel
import google.generativeai as genai

# Configure Gemini
genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel("gemini-1.5-flash")

app = FastAPI()

# In-memory store
user_profiles = {}
sessions = {}

# Models
class Profile(BaseModel):
    user_id: str
    background: str
    goals: str

class ChatMessage(BaseModel):
    user_id: str
    chapter_id: str
    message: str

@app.get("/")
def root():
    return {"message": "Backend is running 🚀"}

@app.post("/profile")
def set_profile(profile: Profile):
    user_profiles[profile.user_id] = profile.dict()
    return {"status": "Profile saved", "profile": profile}

@app.post("/upload_chapter/")
async def upload_chapter(user_id: str = Form(...), file: UploadFile = None, text: str = Form(None)):
    if file:
        content = (await file.read()).decode("utf-8")
    else:
        content = text or ""

    chapter_id = f"{user_id}_ch1"
    sessions[chapter_id] = {"chapter": content, "history": []}
    return {"status": "Chapter uploaded", "chapter_id": chapter_id}

@app.post("/chat")
def chat(msg: ChatMessage):
    profile = user_profiles.get(msg.user_id, {})
    chapter_data = sessions.get(msg.chapter_id, {})

    prompt = f"""
You are an interactive tutor.
User profile: {profile}
Material: {chapter_data.get('chapter')}
The student says: {msg.message}

Your task:
- Answer as if role-playing a tutor.
- Use short explanations.
- Provide small exercises or questions.
    """

    response = model.generate_content(prompt)

    chapter_data["history"].append({"user": msg.message, "bot": response.text})
    return {"reply": response.text, "history": chapter_data["history"]}
