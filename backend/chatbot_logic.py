import openai
import uuid
from backend.classification import IssueClassifier

openai.api_key = "YOUR_OPENAI_KEY"

SESSIONS = {}  # session_id → conversation state

class ChatEngine:
    def __init__(self):
        self.classifier = IssueClassifier()

    def _init_session(self):
        return {
            "stage": "greeting",
            "lead": {
                "name": None,
                "phone": None,
                "address": None,
                "issue": None,
                "preferred_time": None
            },
            "lead_complete": False
        }

    def _ai_reply(self, user_msg):
        prompt = f"""
You are a friendly plumbing assistant. Keep replies warm, short, helpful.
User said: {user_msg}
Respond as the assistant.
"""
        resp = openai.ChatCompletion.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        return resp["choices"][0]["message"]["content"]

    def process_message(self, session_id, msg):
        if session_id not in SESSIONS:
            SESSIONS[session_id] = self._init_session()

        session = SESSIONS[session_id]
        lead = session["lead"]
        stage = session["stage"]

        # ---------------------- RULE-BASED FLOW ---------------------- #
        if stage == "greeting":
            session["stage"] = "ask_name"
            return "Hi! I’m your plumbing assistant. Can I have your name?", session

        if stage == "ask_name":
            lead["name"] = msg
            session["stage"] = "ask_phone"
            return f"Thanks {msg}! Can I get your phone number?", session

        if stage == "ask_phone":
            lead["phone"] = msg
            session["stage"] = "ask_address"
            return "Got it. What’s your address?", session

        if stage == "ask_address":
            lead["address"] = msg
            session["stage"] = "ask_issue"
            return "Thanks! Can you describe the plumbing issue?", session

        if stage == "ask_issue":
            lead["issue"] = msg
            emergency = self.classifier.is_emergency(msg)
            session["stage"] = "ask_time"

            if emergency:
                return "This sounds urgent! When would you like us to come?", session
            else:
                return "Sounds good. What time should we schedule your visit?", session

        if stage == "ask_time":
            lead["preferred_time"] = msg
            session["lead_complete"] = True
            session["stage"] = "completed"

            return (
                "Perfect! I’ve saved your details. A plumber will reach out shortly.",
                session
            )

        # ---------------------- AI FALLBACK ---------------------- #
        ai_response = self._ai_reply(msg)
        return ai_response, session
