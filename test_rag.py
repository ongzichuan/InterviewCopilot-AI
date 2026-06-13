from services.rag_service import retrieve_context
from services.openai_service import generate_answer

question = input(
    "Enter Question: "
)

context = retrieve_context(question)

print("\n")
print("=" * 50)
print("CONTEXT")
print("=" * 50)

print(
    context[:2000]
)

answer = generate_answer(
    question,
    context
)

print("\n")
print("=" * 50)
print("ANSWER")
print("=" * 50)
print(answer)