conversation_history = []


def add_exchange(question, answer):
    conversation_history.append(
        {
            "question": question,
            "answer": answer
        }
    )

    if len(conversation_history) > 6:
        conversation_history.pop(0)


def get_memory_context():
    if not conversation_history:
        return ""

    memory_text = "Previous interview conversation:\n"

    for item in conversation_history:
        memory_text += f"\nInterviewer asked: {item['question']}\n"
        memory_text += f"Candidate answered: {item['answer']}\n"

    return memory_text