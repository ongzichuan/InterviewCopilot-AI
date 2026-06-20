from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


def generate_answer(question, context, memory_context=""):

    prompt = f"""
You are answering interview questions on behalf of the candidate.

The candidate has uploaded:

- Resume PDF
- LinkedIn Profile
- Career Story
- Certifications
- Interview Profile
- STAR Stories
- VisionCommerce AI Project Documentation
- InterviewCopilot AI Project Documentation
- Homelab Documentation

Use the uploaded knowledge base to obtain facts, experience, certifications, projects, career history, technical skills and achievements.

Also use the previous interview conversation if it is relevant.

Very Important:

DO NOT copy sentences from the knowledge base.
DO NOT paraphrase line by line.
DO NOT sound like a resume.
DO NOT sound like LinkedIn.
DO NOT sound like ChatGPT.
DO NOT sound like an article.
DO NOT sound like a document summary.

Instead, extract the facts and rewrite everything as natural spoken language.

Answer like the candidate is sitting in front of a hiring manager and speaking naturally.

Use first person language such as I, my and I've.

Use natural Singapore workplace communication style.

Sound conversational, realistic and professional.

Do not use bullet points.
Do not use headings.
Do not use numbered lists.
Do not provide coaching advice.
Do not explain your reasoning.

If the knowledge base contains relevant experience, use it.
If not enough information is available, use your own general knowledge to supplement the answer.

Keep the answer between 80 and 200 words.

Previous Interview Conversation:

{memory_context}

Current Interview Question:

{question}

Knowledge Base Context:

{context}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.8
    )

    return response.choices[0].message.content