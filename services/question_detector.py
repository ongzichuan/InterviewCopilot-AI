def is_interview_question(text):

    text = text.lower().strip()

    keywords = [

        "tell me",

        "tell us",

        "describe",

        "walk me through",

        "what",

        "why",

        "how",

        "can you",

        "would you",

        "could you",

        "share",

        "explain",

        "introduce yourself",

        "strength",

        "weakness",

        "challenge",

        "project",

        "experience",

        "motivate",

        "hire you",

        "career",

        "background"
    ]

    for keyword in keywords:

        if keyword in text:

            return True

    return False