import customtkinter as ctk

from services.rag_service import retrieve_context
from services.openai_service import generate_answer
from services.speech_service import start_transcription
from services.memory_service import add_exchange, get_memory_context

from services.transcript_buffer import (
    add_text,
    get_buffer,
    clear_buffer,
    start_timer
)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("InterviewCopilot AI")
app.geometry("1400x1000")

is_generating = False


def process_buffer():

    global is_generating

    if is_generating:
        return

    full_question = get_buffer()

    clear_buffer()

    if not full_question:
        return

    app.after(
        0,
        handle_final_question,
        full_question
    )


def handle_final_question(text):

    question_box.delete(
        "1.0",
        "end"
    )

    question_box.insert(
        "end",
        text
    )

    generate()


def handle_transcript(text):

    transcript_box.insert(
        "end",
        text + "\n"
    )

    transcript_box.see("end")

    add_text(text)

    start_timer(
        2,
        process_buffer
    )


def update_transcript(text):

    app.after(
        0,
        handle_transcript,
        text
    )


def generate():

    global is_generating

    if is_generating:
        return

    is_generating = True

    question = question_box.get(
        "1.0",
        "end"
    ).strip()

    if not question:

        answer_box.delete(
            "1.0",
            "end"
        )

        answer_box.insert(
            "end",
            "Please enter an interview question."
        )

        is_generating = False

        return

    answer_box.delete(
        "1.0",
        "end"
    )

    answer_box.insert(
        "end",
        "Generating answer..."
    )

    app.update()

    try:

        context = retrieve_context(
            question
        )

        memory_context = get_memory_context()

        context_box.delete(
            "1.0",
            "end"
        )

        context_box.insert(
            "end",
            context[:3000]
        )

        answer = generate_answer(
            question,
            context,
            memory_context
        )

        answer_box.delete(
            "1.0",
            "end"
        )

        answer_box.insert(
            "end",
            answer
        )

        answer_box.see("end")

        add_exchange(
            question,
            answer
        )

    except Exception as e:

        answer_box.delete(
            "1.0",
            "end"
        )

        answer_box.insert(
            "end",
            f"Error: {str(e)}"
        )

    finally:

        is_generating = False


title_label = ctk.CTkLabel(
    app,
    text="InterviewCopilot AI",
    font=("Arial", 28, "bold")
)

title_label.pack(
    pady=15
)

transcript_label = ctk.CTkLabel(
    app,
    text="Live Transcript"
)

transcript_label.pack(
    pady=5
)

transcript_box = ctk.CTkTextbox(
    app,
    width=1200,
    height=150
)

transcript_box.pack(
    pady=10
)

question_label = ctk.CTkLabel(
    app,
    text="Current Transcript"
)

question_label.pack(
    pady=5
)

question_box = ctk.CTkTextbox(
    app,
    width=1200,
    height=100
)

question_box.pack(
    pady=10
)

generate_btn = ctk.CTkButton(
    app,
    text="Generate Answer",
    command=generate,
    width=200,
    height=40
)

generate_btn.pack(
    pady=10
)

answer_label = ctk.CTkLabel(
    app,
    text="Suggested Interview Answer"
)

answer_label.pack(
    pady=5
)

answer_box = ctk.CTkTextbox(
    app,
    width=1200,
    height=250
)

answer_box.pack(
    pady=10
)

context_label = ctk.CTkLabel(
    app,
    text="Knowledge Base Context"
)

context_label.pack(
    pady=5
)

context_box = ctk.CTkTextbox(
    app,
    width=1200,
    height=200
)

context_box.pack(
    pady=10
)

recognizer = start_transcription(
    update_transcript
)

app.mainloop()