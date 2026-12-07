import base64
import io
import os
from pathlib import Path

import edge_tts
from dotenv import load_dotenv
from groq import Groq

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def transcrever_audio(audio_bytes: bytes, filename: str) -> str:
    transcription = client.audio.transcriptions.create(
        model="whisper-large-v3-turbo",
        language="pt",
        file=(filename, audio_bytes),
    )
    return transcription.text


async def gerar_audio_base64(texto: str) -> str:
    comunicacao = edge_tts.Communicate(texto, voice="pt-BR-AntonioNeural")
    buffer = io.BytesIO()

    async for chunk in comunicacao.stream():
        if chunk["type"] == "audio":
            buffer.write(chunk["data"])

    return base64.b64encode(buffer.getvalue()).decode("utf-8")
