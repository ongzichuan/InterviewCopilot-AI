import time

from services.rag_service import retrieve_context
from services.openai_service import stream_answer
from services.memory_service import (
    get_memory_context,
    add_exchange
)
from services.practice_question_detector import (
    classify_question
)


def review_question(transcript):

    result = classify_question(transcript)

    return {
        "question": result["text"],
        "category": result["category"],
        "is_question": result["is_question"]
    }


def generate_practice_answer(question):

    question = question.strip()

    if not question:
        raise ValueError("Question is empty.")

    started = time.perf_counter()

    rag_started = time.perf_counter()

    context = retrieve_context(question)

    rag_time = time.perf_counter() - rag_started

    memory_context = get_memory_context()

    yield {
        "type": "retrieval",
        "seconds": rag_time
    }

    answer_parts = []
    first_text_time = None

    for chunk in stream_answer(
        question,
        context,
        memory_context
    ):

        if not chunk:
            continue

        if first_text_time is None:

            first_text_time = (
                time.perf_counter() - started
            )

            yield {
                "type": "first_text",
                "seconds": first_text_time
            }

        answer_parts.append(chunk)

        yield {
            "type": "answer_chunk",
            "text": chunk
        }

    answer = "".join(answer_parts).strip()

    if not answer:
        raise RuntimeError(
            "No answer was generated."
        )

    add_exchange(question, answer)

    yield {
        "type": "completed",
        "answer": answer,
        "total_seconds": (
            time.perf_counter() - started
        ),
        "word_count": len(answer.split())
    }