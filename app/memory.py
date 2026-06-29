from collections import defaultdict

conversation_memory = defaultdict(list)

MAX_HISTORY = 10


def add_message(chat_id, role, content):
    conversation_memory[chat_id].append(
        {
            "role": role,
            "content": content
        }
    )

    if len(conversation_memory[chat_id]) > MAX_HISTORY:
        conversation_memory[chat_id] = conversation_memory[chat_id][-MAX_HISTORY:]


def get_history(chat_id):
    return conversation_memory.get(chat_id, [])

