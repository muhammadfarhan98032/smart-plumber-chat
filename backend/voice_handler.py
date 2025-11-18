import openai
import requests
import base64

openai.api_key = "YOUR_OPENAI_KEY"
ELEVEN_API_KEY = "ELEVEN_API_KEY"

class VoiceHandler:

    async def transcribe(self, audio_file):
        audio_bytes = await audio_file.read()
        resp = openai.Audio.transcriptions.create(
            model="whisper-1",
            file=("audio.wav", audio_bytes)
        )
        return resp["text"]

    def text_to_speech(self, text):
        url = "https://api.elevenlabs.io/v1/text-to-speech/EXAVITQu4vr4xnSDxMaL"
        headers = {"xi-api-key": ELEVEN_API_KEY}
        data = {"text": text, "voice_settings": {"stability": 0.5, "similarity_boost": 0.5}}

        resp = requests.post(url, json=data, headers=headers)
        return resp.content
