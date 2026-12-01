import re


QUESTION_PATTERNS = {
    "personal": [
        r"tell me about yourself",
        r"introduce yourself",
        r"walk me through your resume",
        r"tell me about your experience",
        r"describe your experience",
        r"what are your strengths",
        r"what are your weaknesses",
        r"why do you want",
        r"why should we hire",
        r"tell me about your homelab",
    ],

    "experience": [
        r"have you ever",
        r"have you worked",
        r"have you configured",
        r"have you used",
        r"tell me about a time",
        r"describe a situation",
        r"what were your responsibilities",
    ],

    "scenario": [
        r"how would you",
        r"what would you do",
        r"how do you troubleshoot",
        r"how would you handle",
        r"suppose",
        r"imagine that",
        r"what happens if",
    ],

    "follow_up": [
        r"can you elaborate",
        r"could you elaborate",
        r"can you explain further",
        r"tell me more",
        r"give me an example",
        r"can you give an example",
        r"why is that",
    ],

    "technical": [
        r"what is",
        r"what are",
        r"what does",
        r"what do",
        r"what is the difference",
        r"how does",
        r"how do",
        r"how can",
        r"why is",
        r"why do",
        r"why does",
        r"explain",
        r"describe",
        r"define",
        r"compare",
        r"what happens",
        r"can you explain",
        r"could you explain",
    ],
}


def classify_question(text):

    original = text.strip()

    normalized = re.sub(
        r"\s+",
        " ",
        original.lower()
    )

    if not normalized:

        return {
            "text": original,
            "is_question": False,
            "category": "empty"
        }

    for category, patterns in QUESTION_PATTERNS.items():

        for pattern in patterns:

            if re.search(
                r"\b" + pattern + r"\b",
                normalized
            ):

                return {
                    "text": original,
                    "is_question": True,
                    "category": category
                }

    if original.endswith("?"):

        return {
            "text": original,
            "is_question": True,
            "category": "general"
        }

    return {
        "text": original,
        "is_question": False,
        "category": "conversation"
    }