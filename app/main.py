import os
import requests

from fastapi import FastAPI, Request
from dotenv import load_dotenv

from app.memory import add_message, get_history
from app.services.agent_service import run_agent

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

app = FastAPI(title="TokenMaxxing Agent Runtime")


def send_telegram_message(chat_id: int, text: str):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": text[:4000]
    }

    requests.post(url, json=payload, timeout=20)


@app.get("/")
def root():
    return {"status": "TokenMaxxing running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):
    data = await request.json()

    message = data.get("message", {})
    chat = message.get("chat", {})
    text = message.get("text", "")

    chat_id = chat.get("id")

    if not chat_id or not text:
        return {"ok": True}

    try:
        add_message(chat_id, "user", text)

        history = get_history(chat_id)

        conversation_history = ""

        for item in history:
            if item["role"] == "user":
                conversation_history += f"User: {item['content']}\n"
            else:
                conversation_history += f"Assistant: {item['content']}\n"

        response_text = run_agent(
            user_input=text,
            conversation_history=conversation_history
        )

        add_message(chat_id, "assistant", response_text)

        send_telegram_message(
            chat_id,
            response_text
        )

    except Exception as e:
        send_telegram_message(
            chat_id,
            f"Error: {str(e)}"
        )

    return {"ok": True}