from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.chatbot_logic import ChatEngine
from backend.google_sheet import GoogleSheetManager
from backend.voice_handler import VoiceHandler
from backend.classification import IssueClassifier
from backend.security import mask_phone
import uuid
import base64

app = FastAPI()

# CORS for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

chat_engine = ChatEngine()
sheet_manager = GoogleSheetManager()
voice_handler = VoiceHandler()
classifier = IssueClassifier()

# --------- Chat Request Model --------- #
class ChatRequest(BaseModel):
    session_id: str
    message: str

# --------- Chat Endpoint --------- #
@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    response, updated_session = chat_engine.process_message(
        req.session_id,
        req.message
    )

    # If lead is completed, push to Google Sheets
    if updated_session.get("lead_complete", False):
        sheet_manager.store_lead(updated_session)

    return {
        "reply": response,
        "session": updated_session
    }

# --------- Voice: Speech → Text --------- #
@app.post("/voice/stt")
async def stt_endpoint(audio: UploadFile = File(...)):
    text = await voice_handler.transcribe(audio)
    return {"text": text}

# --------- Voice: Text → Speech --------- #
@app.post("/voice/tts")
async def tts_endpoint(text: str = Form(...)):
    audio_bytes = voice_handler.text_to_speech(text)
    encoded_audio = base64.b64encode(audio_bytes).decode()
    return {"audio_base64": encoded_audio}

# --------- Image Upload (Optional) --------- #
@app.post("/upload-image")
async def upload_image(image: UploadFile = File(...)):
    image_bytes = await image.read()
    encoded = base64.b64encode(image_bytes).decode()
    return {"image_base64": encoded}

# --------- Health Check --------- #
@app.get("/")
def home():
    return {"status": "Plumber Assistant Backend Running"}
