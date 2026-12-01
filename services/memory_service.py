import threading

from collections import deque

MAX_EXCHANGES = 20

conversation_history = deque(
    maxlen=MAX_EXCHANGES
)

memory_lock = threading.RLock()


def add_exchange(question, answer):

    with memory_lock:

        conversation_history.append({
            "question": question.strip(),
            "answer": answer.strip()
        })


def get_recent_exchanges(limit=6):

    with memory_lock:

        return [
            dict(item)
            for item in list(
                conversation_history
            )[-max(1, limit):]
        ]


def get_memory_context(limit=20):

    exchanges = get_recent_exchanges(limit)

    if not exchanges:
        return ""

    parts = [
        "Previous mock interview practice exchanges.",
        "Generated answers are study examples, not proof of personal experience."
    ]

    for item in exchanges:

        parts.append(
            f'Practice question: {item["question"]}'
        )

        parts.append(
            f'AI-generated sample answer: {item["answer"]}'
        )

    return "\n\n".join(parts)


def get_memory_count():

    with memory_lock:

        return len(conversation_history)


def clear_memory():

    with memory_lock:

        conversation_history.clear()
