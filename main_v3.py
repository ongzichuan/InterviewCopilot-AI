import customtkinter as ctk

from services.speech_service import (
    get_audio_devices,
    get_default_audio_device
)

audio_devices = []

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#111827"
PANEL = "#1f2937"
INPUT_BG = "#0f172a"
BLUE = "#2563eb"
GREEN = "#22c55e"
RED = "#dc2626"
MUTED = "#9ca3af"

app = ctk.CTk()
app.title("InterviewCopilot AI V3")
app.geometry("1280x800")
app.minsize(1000, 650)
app.configure(fg_color=BG)

app.grid_columnconfigure(0, weight=1)
app.grid_rowconfigure(2, weight=1)


def clear_display():

    if answer_busy:
        return

    answer_metrics.clear()
    update_answer_metrics()


    reset_question_review()

    transcript_history.clear()
    transcript_items.clear()

    transcript_box.delete("1.0", "end")
    question_box.delete("1.0", "end")
    answer_box.delete("1.0", "end")
    context_box.delete("1.0", "end")

    volume_meter.set(0)

    statistics_label.configure(
        text="Questions: 0 | Duplicates: 0"
    )

    status_label.configure(
        text="Display cleared."
    )


def toggle_context():

    if context_box.winfo_ismapped():

        context_box.grid_remove()

        context_button.configure(
            text="Show Knowledge Base Context"
        )

    else:

        context_box.grid()

        context_button.configure(
            text="Hide Knowledge Base Context"
        )


# HEADER

header = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

header.grid(
    row=0,
    column=0,
    sticky="ew",
    padx=20,
    pady=(15, 8)
)

header.grid_columnconfigure(0, weight=1)

ctk.CTkLabel(
    header,
    text="InterviewCopilot AI V3",
    font=("Arial", 26, "bold")
).grid(row=0, column=0, sticky="w")

ctk.CTkLabel(
    header,
    text="Network Engineering Mock Interview Practice",
    font=("Arial", 12),
    text_color=MUTED
).grid(row=1, column=0, sticky="w")

session_label = ctk.CTkLabel(
    header,
    text="IDLE",
    text_color=MUTED,
    font=("Arial", 15, "bold")
)

session_label.grid(
    row=0,
    column=1,
    rowspan=2,
    padx=10
)


# AUDIO CONTROL PANEL

audio_panel = ctk.CTkFrame(
    app,
    fg_color=PANEL,
    corner_radius=10
)

audio_panel.grid(
    row=1,
    column=0,
    sticky="ew",
    padx=20,
    pady=5
)

audio_panel.grid_columnconfigure(1, weight=1)

ctk.CTkLabel(
    audio_panel,
    text="Audio Input"
).grid(
    row=0,
    column=0,
    padx=12,
    pady=12
)

device_menu = ctk.CTkOptionMenu(
    audio_panel,
    values=["Audio device not connected"],
    state="disabled"
)

device_menu.grid(
    row=0,
    column=1,
    sticky="ew",
    padx=5
)

refresh_button = ctk.CTkButton(
    audio_panel,
    text="Refresh",
    width=80,
    state="disabled"
)

refresh_button.grid(
    row=0,
    column=2,
    padx=5
)

start_button = ctk.CTkButton(
    audio_panel,
    text="Start Listening",
    fg_color="#166534",
    state="disabled"
)

start_button.grid(
    row=0,
    column=3,
    padx=5
)

stop_button = ctk.CTkButton(
    audio_panel,
    text="Stop Listening",
    fg_color=RED,
    state="disabled"
)

stop_button.grid(
    row=0,
    column=4,
    padx=5
)

clear_button = ctk.CTkButton(
    audio_panel,
    text="Clear",
    width=70,
    fg_color="#374151",
    command=clear_display
)

clear_button.grid(
    row=0,
    column=5,
    padx=(5, 12)
)

consent_checkbox = ctk.CTkCheckBox(
    audio_panel,
    text="Own speech or consented mock interview session"
)

consent_checkbox.grid(
    row=1,
    column=0,
    columnspan=6,
    sticky="w",
    padx=12,
    pady=5
)

ctk.CTkLabel(
    audio_panel,
    text="Audio level"
).grid(
    row=2,
    column=0,
    padx=12,
    pady=10
)

volume_meter = ctk.CTkProgressBar(
    audio_panel,
    progress_color=GREEN,
    height=10
)

volume_meter.grid(
    row=2,
    column=1,
    columnspan=3,
    sticky="ew",
    padx=5
)

volume_meter.set(0)

timer_label = ctk.CTkLabel(
    audio_panel,
    text="00:00",
    font=("Arial", 20, "bold")
)

timer_label.grid(
    row=2,
    column=4,
    columnspan=2
)


# MAIN WORKSPACE

workspace = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

workspace.grid(
    row=2,
    column=0,
    sticky="nsew",
    padx=20,
    pady=8
)

workspace.grid_columnconfigure(
    0, weight=2, uniform="workspace"
)

workspace.grid_columnconfigure(
    1, weight=3, uniform="workspace"
)

workspace.grid_rowconfigure(0, weight=1)


# LEFT PANEL

left_panel = ctk.CTkFrame(
    workspace,
    fg_color=PANEL
)

left_panel.grid(
    row=0,
    column=0,
    sticky="nsew",
    padx=(0, 6)
)

left_panel.grid_columnconfigure(0, weight=1)
left_panel.grid_rowconfigure(1, weight=3)
left_panel.grid_rowconfigure(4, weight=2)

ctk.CTkLabel(
    left_panel,
    text="Live Practice Transcript",
    font=("Arial", 16, "bold")
).grid(
    row=0,
    column=0,
    sticky="w",
    padx=12,
    pady=10
)

transcript_box = ctk.CTkTextbox(
    left_panel,
    fg_color=INPUT_BG,
    font=("Arial", 14),
    wrap="word"
)

transcript_box.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=12,
    pady=(0, 8)
)

ctk.CTkLabel(
    left_panel,
    text="Question Review Queue",
    font=("Arial", 15, "bold")
).grid(
    row=2,
    column=0,
    sticky="w",
    padx=12
)

queue_menu = ctk.CTkOptionMenu(
    left_panel,
    values=["No pending questions"],
    state="disabled"
)

queue_menu.grid(
    row=3,
    column=0,
    sticky="ew",
    padx=12,
    pady=8
)

question_box = ctk.CTkTextbox(
    left_panel,
    fg_color=INPUT_BG,
    font=("Arial", 15),
    wrap="word",
    height=100
)

question_box.grid(
    row=4,
    column=0,
    sticky="nsew",
    padx=12,
    pady=5
)

generate_button = ctk.CTkButton(
    left_panel,
    text="Generate Practice Answer",
    height=42,
    font=("Arial", 14, "bold"),
    fg_color=BLUE,
    state="disabled"
)

generate_button.grid(
    row=5,
    column=0,
    sticky="ew",
    padx=12,
    pady=12
)


# RIGHT PANEL

right_panel = ctk.CTkFrame(
    workspace,
    fg_color=PANEL
)

right_panel.grid(
    row=0,
    column=1,
    sticky="nsew",
    padx=(6, 0)
)

right_panel.grid_columnconfigure(0, weight=1)
right_panel.grid_rowconfigure(1, weight=1)

ctk.CTkLabel(
    right_panel,
    text="Suggested Practice Answer",
    font=("Arial", 16, "bold")
).grid(
    row=0,
    column=0,
    sticky="w",
    padx=12,
    pady=10
)

answer_box = ctk.CTkTextbox(
    right_panel,
    fg_color=INPUT_BG,
    font=("Arial", 17),
    wrap="word"
)

answer_box.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=12,
    pady=(0, 12)
)


# KNOWLEDGE BASE CONTEXT

context_panel = ctk.CTkFrame(
    app,
    fg_color=PANEL
)

context_panel.grid(
    row=3,
    column=0,
    sticky="ew",
    padx=20,
    pady=5
)

context_panel.grid_columnconfigure(0, weight=1)

context_button = ctk.CTkButton(
    context_panel,
    text="Show Knowledge Base Context",
    fg_color="#374151",
    command=toggle_context
)

context_button.grid(
    row=0,
    column=0,
    sticky="ew",
    padx=10,
    pady=8
)

context_box = ctk.CTkTextbox(
    context_panel,
    height=120,
    fg_color=INPUT_BG,
    font=("Arial", 12),
    wrap="word"
)

context_box.grid(
    row=1,
    column=0,
    sticky="ew",
    padx=12,
    pady=(0, 12)
)

context_box.grid_remove()


# FOOTER

footer = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

footer.grid(
    row=4,
    column=0,
    sticky="ew",
    padx=20,
    pady=(5, 12)
)

footer.grid_columnconfigure(0, weight=1)

status_label = ctk.CTkLabel(
    footer,
    text="V3 interface ready. Services not connected.",
    text_color=GREEN,
    font=("Arial", 12)
)

status_label.grid(
    row=0,
    column=0,
    sticky="w"
)

statistics_label = ctk.CTkLabel(
    footer,
    text="Questions: 0 | Duplicates: 0",
    text_color=MUTED,
    font=("Arial", 11)
)

statistics_label.grid(
    row=1,
    column=0,
    sticky="w"
)

performance_label = ctk.CTkLabel(
    footer,
    text="RAG: -- | First text: -- | Total: --",
    text_color=MUTED,
    font=("Arial", 11)
)

performance_label.grid(
    row=1,
    column=1,
    sticky="e"
)


def get_selected_device():

    selected = device_menu.get()

    for device in audio_devices:

        if device["label"] == selected:
            return device

    return None


def on_device_selected(selected):

    device = get_selected_device()

    if device is None:
        return

    status_label.configure(
        text=(
            f'Audio device selected: {device["name"]} | '
            f'{device["sample_rate"]} Hz'
        ),
        text_color=GREEN
    )


def refresh_audio_devices():

    global audio_devices

    try:

        audio_devices = get_audio_devices(
            mme_only=True
        )

        if not audio_devices:

            device_menu.configure(
                values=["No audio devices found"],
                state="disabled"
            )

            device_menu.set(
                "No audio devices found"
            )

            status_label.configure(
                text="No compatible audio devices found.",
                text_color=RED
            )

            return

        labels = [
            device["label"]
            for device in audio_devices
        ]

        device_menu.configure(
            values=labels,
            state="normal",
            command=on_device_selected
        )

        default = get_default_audio_device(
            audio_devices
        )

        if default in audio_devices:

            device_menu.set(default["label"])

        else:

            device_menu.set(labels[0])

        on_device_selected(device_menu.get())

    except Exception as e:

        status_label.configure(
            text=f"Audio device error: {e}",
            text_color=RED
        )


refresh_button.configure(
    command=refresh_audio_devices,
    state="normal"
)

refresh_audio_devices()


import queue

from services.practice_audio_capture import (
    PracticeAudioCapture
)

ui_events = queue.Queue()
session_active = False

transcript_items = {}
transcript_history = []

from services.practice_question_queue import (
    PracticeQuestionQueue
)

question_queue = PracticeQuestionQueue(
    duplicate_window=15
)

review_questions = {}
question_counter = 0

import threading

from services.practice_pipeline import (
    generate_practice_answer
)

answer_busy = False
answer_metrics = {}

from services.semantic_question_detector import (
    classify_semantic_question
)

semantic_jobs = queue.Queue()
semantic_generation = 0





def audio_event(event, data=None):

    ui_events.put((event, data))


audio_capture = PracticeAudioCapture(
    audio_event
)


from services.session_monitor import SessionMonitor

session_monitor = SessionMonitor()


def start_listening():

    global session_active

    if answer_busy:

        status_label.configure(
            text="Wait for the current practice answer to finish.",
            text_color=RED
        )

        return

    if session_active:
        return

    if not consent_checkbox.get():

        status_label.configure(
            text="Please confirm mock interview consent first.",
            text_color=RED
        )

        return

    device = get_selected_device()

    if device is None:

        status_label.configure(
            text="Select an audio device first.",
            text_color=RED
        )

        return

    reset_question_review()

    transcript_history.clear()
    transcript_items.clear()

    render_transcript()

    question_box.delete("1.0", "end")
    answer_box.delete("1.0", "end")

    answer_metrics.clear()
    update_answer_metrics()

    session_monitor.reset()

    session_active = True

    start_button.configure(state="disabled")
    stop_button.configure(state="normal")
    device_menu.configure(state="disabled")
    refresh_button.configure(state="disabled")
    consent_checkbox.configure(state="disabled")
    clear_button.configure(state="disabled")

    session_label.configure(
        text="CONNECTING",
        text_color=MUTED
    )

    status_label.configure(
        text="Connecting live transcription...",
        text_color=MUTED
    )

    timer_label.configure(text="00:00")

    if not audio_capture.start(device["id"]):

        audio_event(
            "error",
            "Audio worker already running."
        )

        audio_event("stopped")


def stop_listening():

    global semantic_generation

    semantic_generation += 1

    auto_mode.deselect()

    automatic_jobs.clear()

    stop_button.configure(state="disabled")

    session_label.configure(
        text="STOPPING",
        text_color=MUTED
    )

    audio_capture.stop()


def process_audio_events():

    global session_active

    for _ in range(200):

        try:

            event, data = ui_events.get_nowait()

        except queue.Empty:

            break

        if event in ("semantic_result", "semantic_error"):

            if data["generation"] == semantic_generation:

                session_monitor.record(event, data)

        else:

            session_monitor.record(event, data)

        if event == "started":

            session_label.configure(
                text="LISTENING",
                text_color=GREEN
            )

            status_label.configure(
                text=f"Capturing audio: {data}",
                text_color=GREEN
            )

        elif event == "transcript_delta":

            item_id = data["id"]

            transcript_items[item_id] = (
                transcript_items.get(item_id, "")
                + data["text"]
            )

            render_transcript()

        elif event == "transcript_completed":

            print("[DEBUG] TRANSCRIPT COMPLETED:", data, flush=True)

            item_id = data["id"]

            final_text = data["text"].strip()

            transcript_items.pop(item_id, None)

            if final_text:

                transcript_history.append(final_text)

                submit_practice_question(final_text)

            render_transcript()

            status_label.configure(
                text="Practice transcript received.",
                text_color=GREEN
            )

        elif event == "speech_started":

            session_label.configure(
                text="SPEECH DETECTED",
                text_color=GREEN
            )

        elif event == "speech_ended":

            print("[DEBUG] SPEECH ENDED", flush=True)

            session_label.configure(
                text="LISTENING",
                text_color=GREEN
            )

        elif event == "answer_retrieval":

            answer_metrics["rag"] = data

            update_answer_metrics()

        elif event == "answer_first_text":

            answer_metrics["first"] = data

            update_answer_metrics()

        elif event == "answer_chunk":

            answer_box.insert("end", data)
            answer_box.see("end")

        elif event == "answer_completed":

            answer_metrics["total"] = data["total_seconds"]
            answer_metrics["words"] = data["word_count"]

            update_answer_metrics()

            status_label.configure(
                text="Practice answer completed.",
                text_color=GREEN
            )

            finish_answer_generation()

        elif event == "answer_error":

            status_label.configure(
                text=f"Answer error: {data}",
                text_color=RED
            )

            finish_answer_generation()

        elif event == "semantic_result":

            if data["generation"] == semantic_generation:

                handle_semantic_result(
                    data["result"]
                )

        elif event == "semantic_error":

            if data["generation"] == semantic_generation:

                status_label.configure(
                    text=f'Semantic error: {data["error"]}',
                    text_color=RED
                )

        elif event == "audio_level":

            volume_meter.set(data)

        elif event == "elapsed":

            minutes, seconds = divmod(data, 60)

            timer_label.configure(
                text=f"{minutes:02d}:{seconds:02d}"
            )

        elif event == "warning":

            status_label.configure(
                text=f"Audio warning: {data}",
                text_color=MUTED
            )

        elif event == "error":

            automatic_jobs.clear()

            auto_mode.deselect()

            audio_capture.stop()

            status_label.configure(
                text=f"Audio error: {data}",
                text_color=RED
            )

        elif event == "stopped":

            print(
                session_monitor.report(),
                flush=True
            )

            automatic_jobs.clear()

            auto_mode.deselect()

            session_active = False

            session_label.configure(
                text="IDLE",
                text_color=MUTED
            )

            volume_meter.set(0)

            start_button.configure(state="normal")
            stop_button.configure(state="disabled")
            device_menu.configure(state="normal")
            refresh_button.configure(state="normal")
            consent_checkbox.configure(state="normal")
            clear_button.configure(state="normal")

            if not status_label.cget("text").startswith(
                "Audio error:"
            ):

                status_label.configure(
                    text="Listening stopped.",
                    text_color=GREEN
                )

    app.after(30, process_audio_events)


def close_application():

    global semantic_generation

    semantic_generation += 1

    automatic_jobs.clear()

    audio_capture.stop()

    app.destroy()


start_button.configure(
    command=start_listening,
    state="normal"
)

stop_button.configure(
    command=stop_listening,
    state="disabled"
)

app.protocol(
    "WM_DELETE_WINDOW",
    close_application
)

app.after(30, process_audio_events)



def render_transcript():

    completed = "\n\n".join(
        transcript_history
    )

    partial = "\n".join(
        transcript_items.values()
    )

    combined = "\n\n".join(
        part for part in (completed, partial)
        if part
    )

    transcript_box.delete("1.0", "end")
    transcript_box.insert("1.0", combined)
    transcript_box.see("end")



def update_question_statistics():

    stats = question_queue.get_statistics()

    statistics_label.configure(
        text=(
            f'Questions: {stats["accepted"]} | '
            f'Duplicates: {stats["duplicates"]} | '
            f'Ignored: {stats["ignored"]}'
        )
    )


def select_practice_question(selected):

    if answer_busy:
        return

    question = review_questions.get(selected)

    if question is None:
        return

    question_box.delete("1.0", "end")

    question_box.insert(
        "1.0",
        question["text"]
    )

    status_label.configure(
        text=(
            "Question selected: "
            + question["category"].replace("_", " ").title()
        ),
        text_color=GREEN
    )



from services.memory_service import (
    get_memory_context,
    clear_memory
)


def semantic_worker():

    recent_questions = []
    worker_generation = None

    while True:

        generation, transcript = semantic_jobs.get()

        if generation != worker_generation:

            recent_questions.clear()

            worker_generation = generation

        try:

            context_parts = [
                get_memory_context(limit=6)
            ]

            if recent_questions:

                context_parts.append(
                    "Recently detected practice questions:"
                )

                context_parts.extend(
                    recent_questions[-6:]
                )

            conversation_context = "\n".join(
                part for part in context_parts
                if part
            )

            result = classify_semantic_question(
                transcript,
                conversation_context
            )

            if result.get("is_question"):

                recent_questions.append(
                    result["text"]
                )

                recent_questions = (
                    recent_questions[-6:]
                )

            audio_event(
                "semantic_result",
                {
                    "generation": generation,
                    "result": result
                }
            )

        except Exception as e:

            audio_event(
                "semantic_error",
                {
                    "generation": generation,
                    "error": str(e)
                }
            )

        finally:

            semantic_jobs.task_done()


def submit_practice_question(transcript):

    transcript = transcript.strip()

    if not transcript:
        return

    semantic_jobs.put(
        (semantic_generation, transcript)
    )

    print(
        "[SEMANTIC INPUT]",
        transcript,
        flush=True
    )


def handle_semantic_result(result):

    global question_counter

    print(
        "[SEMANTIC RESULT]",
        result,
        flush=True
    )

    accepted = question_queue.submit_classified(
        result
    )

    update_question_statistics()

    if accepted is None:
        return

    question = question_queue.get_next_question()

    if question is None:
        return

    question_counter += 1

    short_text = question["text"]

    if len(short_text) > 65:

        short_text = short_text[:62] + "..."

    label = (
        f'{question_counter:02d} | '
        f'{short_text}'
    )

    review_questions[label] = question

    queue_menu.configure(
        values=list(review_questions.keys()),
        state=(
            "disabled" if answer_busy
            else "normal"
        ),
        command=select_practice_question
    )

    if not answer_busy:

        queue_menu.set(label)

        select_practice_question(label)

        status_label.configure(
            text=(
                f'Question detected | '
                f'{question["source"]} | '
                f'{question["detection_seconds"]:.2f}s'
            ),
            text_color=GREEN
        )


    schedule_practice_answer(label)


def reset_question_review():

    global question_counter
    global semantic_generation

    semantic_generation += 1

    clear_memory()

    automatic_jobs.clear()

    question_queue.clear()

    review_questions.clear()

    question_counter = 0

    queue_menu.configure(
        values=["No pending questions"],
        state="disabled"
    )

    queue_menu.set("No pending questions")

    update_question_statistics()



def update_answer_metrics():

    rag = answer_metrics.get("rag")
    first = answer_metrics.get("first")
    total = answer_metrics.get("total")
    words = answer_metrics.get("words")

    rag_text = (
        f"{rag * 1000:.0f} ms"
        if rag is not None else "--"
    )

    first_text = (
        f"{first:.2f} s"
        if first is not None else "--"
    )

    total_text = (
        f"{total:.2f} s"
        if total is not None else "--"
    )

    word_text = (
        str(words)
        if words is not None else "--"
    )

    performance_label.configure(
        text=(
            f"RAG: {rag_text} | "
            f"First text: {first_text} | "
            f"Total: {total_text} | "
            f"Words: {word_text}"
        )
    )


def answer_worker(question):

    try:

        for event in generate_practice_answer(
            question
        ):

            event_type = event["type"]

            if event_type == "retrieval":

                audio_event(
                    "answer_retrieval",
                    event["seconds"]
                )

            elif event_type == "first_text":

                audio_event(
                    "answer_first_text",
                    event["seconds"]
                )

            elif event_type == "answer_chunk":

                audio_event(
                    "answer_chunk",
                    event["text"]
                )

            elif event_type == "completed":

                audio_event(
                    "answer_completed",
                    event
                )

    except Exception as e:

        audio_event(
            "answer_error",
            str(e)
        )


def start_answer_generation():

    global answer_busy

    if answer_busy:
        return

    if not consent_checkbox.get():

        status_label.configure(
            text="Confirm mock interview consent first.",
            text_color=RED
        )

        return

    question = question_box.get(
        "1.0", "end"
    ).strip()

    if not question:

        status_label.configure(
            text="Select or enter a practice question.",
            text_color=RED
        )

        return

    answer_busy = True

    answer_metrics.clear()
    update_answer_metrics()

    answer_box.delete("1.0", "end")

    generate_button.configure(
        state="disabled",
        text="Generating..."
    )

    queue_menu.configure(state="disabled")
    clear_button.configure(state="disabled")
    question_box.configure(state="disabled")

    status_label.configure(
        text="Retrieving knowledge and generating answer...",
        text_color=MUTED
    )

    threading.Thread(
        target=answer_worker,
        args=(question,),
        daemon=True
    ).start()


def finish_answer_generation():

    global answer_busy

    answer_busy = False

    generate_button.configure(
        state="normal",
        text="Generate Practice Answer"
    )

    question_box.configure(state="normal")

    if review_questions:

        queue_menu.configure(
            state="normal"
        )

    if not session_active:

        clear_button.configure(
            state="normal"
        )


    app.after(50, process_automatic_jobs)


generate_button.configure(
    command=start_answer_generation,
    state="normal"
)

threading.Thread(
    target=semantic_worker,
    daemon=True
).start()


from collections import deque

automatic_jobs = deque()

auto_mode = ctk.CTkSwitch(
    footer,
    text="Automatic Mock Practice",
    font=("Arial", 12, "bold"),
    progress_color=GREEN
)

auto_mode.grid(
    row=0,
    column=1,
    sticky="e",
    padx=10
)

auto_mode.deselect()


def automatic_mode_enabled():

    return bool(
        auto_mode.get()
        and consent_checkbox.get()
        and session_active
    )


def schedule_practice_answer(label):

    if not automatic_mode_enabled():
        return

    automatic_jobs.append(label)

    process_automatic_jobs()


def process_automatic_jobs():

    if not automatic_mode_enabled():

        automatic_jobs.clear()
        return

    if answer_busy:
        return

    while automatic_jobs:

        label = automatic_jobs.popleft()

        if label not in review_questions:
            continue

        queue_menu.set(label)

        select_practice_question(label)

        start_answer_generation()

        break


def on_auto_mode_changed():

    if auto_mode.get():

        if not consent_checkbox.get():

            auto_mode.deselect()

            status_label.configure(
                text="Confirm mock practice consent first.",
                text_color=RED
            )

            return

        status_label.configure(
            text="Automatic mock practice enabled.",
            text_color=GREEN
        )

    else:

        automatic_jobs.clear()

        status_label.configure(
            text="Manual practice mode enabled.",
            text_color=GREEN
        )


auto_mode.configure(
    command=on_auto_mode_changed
)


monitor_window = None


def show_session_monitor(event=None):

    global monitor_window

    if (
        monitor_window is not None
        and monitor_window.winfo_exists()
    ):

        monitor_window.lift()

        return

    monitor_window = ctk.CTkToplevel(app)

    monitor_window.title(
        "InterviewCopilot V3 - Session Monitor"
    )

    monitor_window.geometry("650x720")

    report_box = ctk.CTkTextbox(
        monitor_window,
        font=("Consolas", 13),
        wrap="word"
    )

    report_box.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    window = monitor_window

    def refresh_report():

        if not window.winfo_exists():
            return

        stats = question_queue.get_statistics()

        report = (
            session_monitor.report()
            + "\n\nQUESTION QUEUE"
            + "\nAccepted: "
            + str(stats["accepted"])
            + "\nDuplicates: "
            + str(stats["duplicates"])
            + "\nPending automatic answers: "
            + str(len(automatic_jobs))
            + "\nPending semantic jobs: "
            + str(semantic_jobs.qsize())
        )

        report_box.configure(state="normal")

        report_box.delete("1.0", "end")

        report_box.insert("1.0", report)

        report_box.configure(state="disabled")

        window.after(
            1000,
            refresh_report
        )

    refresh_report()


app.bind("<F9>", show_session_monitor)

app.mainloop()





