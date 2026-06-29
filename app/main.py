
import os
import requests
from fastapi import FastAPI, Request
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from app.memory import add_message, get_history

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

app = FastAPI(title="TokenMaxxing Agent Runtime")

llm = ChatOpenAI(
    model="gpt-4o-mini",
    api_key=OPENAI_API_KEY,
    temperature=0.3
)


def load_soul():
    try:
        with open("app/soul.md", "r", encoding="utf-8") as file:
            return file.read()
    except Exception:
        return """
You are TokenMaxxing, an Agentic AI assistant.
Answer clearly and practically.
"""


SYSTEM_PROMPT = load_soul()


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

        # Save current user message
        add_message(chat_id, "user", text)

        # Build conversation history
        messages = [
            SystemMessage(content=SYSTEM_PROMPT)
        ]

        history = get_history(chat_id)

        for item in history:

            if item["role"] == "user":
                messages.append(
                    HumanMessage(content=item["content"])
                )
            else:
                messages.append(
                    SystemMessage(content=item["content"])
                )

        # Ask OpenAI
        response = llm.invoke(messages)

        # Save assistant reply into memory
        add_message(chat_id, "assistant", response.content)

        # Reply to Telegram
        send_telegram_message(chat_id, response.content)

    except Exception as e:

        send_telegram_message(
            chat_id,
            f"Error: {str(e)}"
        )

    return {"ok": True}

