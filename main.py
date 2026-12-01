import time
import queue
import threading
import customtkinter as ctk

from services.rag_service import retrieve_context
from services.openai_service import stream_answer

from services.speech_service import (
    record_and_transcribe,
    get_audio_devices,
    get_default_audio_device
)

from services.memory_service import (
    add_exchange,
    get_memory_context
)


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()

app.title("InterviewCopilot AI V2 - Practice Edition")
app.geometry("1280x800")
app.minsize(900, 650)

BG = "#111827"
PANEL = "#1f2937"
INPUT_BG = "#111827"
BLUE = "#2563eb"
GREEN = "#22c55e"
YELLOW = "#eab308"
RED = "#ef4444"
MUTED = "#9ca3af"
WHITE = "#f9fafb"

app.configure(fg_color=BG)

ui_queue = queue.Queue()

is_busy = False
is_closing = False
context_visible = False

audio_devices = {}

NO_AUDIO_DEVICE = "No audio input detected"


# ==================================================
# APPLICATION HELPERS
# ==================================================

def set_status(message, color=MUTED):

    status_label.configure(
        text=message,
        text_color=color
    )


def replace_text(widget, text):

    widget.delete("1.0", "end")
    widget.insert("end", text)


def set_busy(busy):

    global is_busy

    is_busy = busy

    state = "disabled" if busy else "normal"

    generate_btn.configure(state=state)
    clear_btn.configure(state=state)
    duration_menu.configure(state=state)
    refresh_audio_btn.configure(state=state)

    audio_state = (
        "disabled"
        if busy or not audio_devices
        else "normal"
    )

    audio_menu.configure(state=audio_state)
    record_btn.configure(state=audio_state)


def reset_audio_display():

    countdown_label.configure(text="00:00")

    recording_progress.set(0)
    volume_meter.set(0)

    volume_meter.configure(
        progress_color=GREEN
    )

    audio_phase_label.configure(
        text="Idle",
        text_color=MUTED
    )

    signal_label.configure(
        text="Waiting for audio",
        text_color=MUTED
    )


# ==================================================
# AUDIO DEVICE MANAGEMENT
# ==================================================

def audio_source_changed(selection):

    device = audio_devices.get(selection)

    if device is None:
        return

    audio_info_label.configure(
        text=(
            f"Device {device['id']}"
            f" | {device['hostapi']}"
            f" | {device['sample_rate']} Hz"
        )
    )

    reset_audio_display()

    set_status(
        "Audio source selected. Ready.",
        GREEN
    )


def refresh_audio_devices():

    global audio_devices

    if is_busy:
        return

    previous_selection = audio_var.get()

    try:

        devices = get_audio_devices(
            mme_only=True
        )

        audio_devices = {
            device["label"]: device
            for device in devices
        }

        if not devices:

            audio_menu.configure(
                values=[NO_AUDIO_DEVICE],
                state="disabled"
            )

            audio_var.set(NO_AUDIO_DEVICE)

            audio_info_label.configure(
                text="No compatible audio input detected."
            )

            record_btn.configure(
                state="disabled"
            )

            set_status(
                "No compatible audio input detected.",
                YELLOW
            )

            return

        audio_menu.configure(
            values=list(audio_devices.keys()),
            state="normal"
        )

        if previous_selection in audio_devices:

            selected = audio_devices[
                previous_selection
            ]

        else:

            selected = get_default_audio_device(
                devices
            )

        audio_var.set(selected["label"])

        record_btn.configure(state="normal")

        audio_source_changed(
            selected["label"]
        )

    except Exception as e:

        audio_devices = {}

        audio_menu.configure(
            values=[NO_AUDIO_DEVICE],
            state="disabled"
        )

        audio_var.set(NO_AUDIO_DEVICE)

        record_btn.configure(
            state="disabled"
        )

        audio_info_label.configure(
            text="Audio detection failed."
        )

        set_status(
            f"Audio detection error: {e}",
            RED
        )


# ==================================================
# AUDIO RECORDING
# ==================================================

def audio_event_callback(event, data):

    ui_queue.put((event, data))


def recording_worker(seconds, device_id):

    try:

        transcript = record_and_transcribe(
            seconds=seconds,
            device_id=device_id,
            event_callback=audio_event_callback
        )

        if transcript:

            ui_queue.put(
                ("transcript", transcript)
            )

            ui_queue.put(
                ("audio_phase", "Completed")
            )

            ui_queue.put(
                (
                    "status",
                    "Recording transcribed. Ready for practice."
                )
            )

        else:

            ui_queue.put(
                ("audio_phase", "No speech detected")
            )

            ui_queue.put(
                (
                    "warning",
                    "No speech detected. Please try again."
                )
            )

    except Exception as e:

        ui_queue.put(
            ("audio_phase", "Recording error")
        )

        ui_queue.put(
            ("error", str(e))
        )

    finally:

        ui_queue.put(
            ("finished", None)
        )


def start_recording():

    if is_busy:
        return

    device = audio_devices.get(
        audio_var.get()
    )

    if device is None:

        set_status(
            "Please select a valid audio input.",
            YELLOW
        )

        return

    seconds = int(
        duration_var.get().split()[0]
    )

    set_busy(True)

    reset_audio_display()

    countdown_label.configure(
        text=f"{seconds // 60:02d}:{seconds % 60:02d}"
    )

    audio_phase_label.configure(
        text="Preparing...",
        text_color=YELLOW
    )

    set_status(
        f"Preparing recording from {device['name']}...",
        YELLOW
    )

    performance_label.configure(
        text="Recording audio..."
    )

    worker = threading.Thread(
        target=recording_worker,
        args=(seconds, device["id"]),
        daemon=True
    )

    worker.start()


# ==================================================
# AI ANSWER GENERATION
# ==================================================

def generation_worker(
    question,
    memory_context
):

    try:

        start_time = time.perf_counter()

        context = retrieve_context(question)

        retrieval_time = (
            time.perf_counter() - start_time
        )

        ui_queue.put(
            ("context", context)
        )

        generation_start = time.perf_counter()

        first_text_time = None
        answer_parts = []

        for text in stream_answer(
            question,
            context,
            memory_context
        ):

            if first_text_time is None:

                first_text_time = (
                    time.perf_counter()
                    - generation_start
                )

                ui_queue.put(
                    ("first_text", first_text_time)
                )

            answer_parts.append(text)

            ui_queue.put(
                ("answer_chunk", text)
            )

        full_answer = "".join(answer_parts)

        if not full_answer.strip():

            raise RuntimeError(
                "The model returned an empty answer."
            )

        generation_time = (
            time.perf_counter()
            - generation_start
        )

        ui_queue.put(
            (
                "completed_answer",
                (question, full_answer)
            )
        )

        performance = (
            f"RAG: {retrieval_time * 1000:.1f} ms"
            f" | First text: {first_text_time:.2f}s"
            f" | Generation: {generation_time:.2f}s"
            f" | Words: {len(full_answer.split())}"
        )

        ui_queue.put(
            ("performance", performance)
        )

        ui_queue.put(
            ("status", "Practice answer completed.")
        )

    except Exception as e:

        ui_queue.put(
            ("error", str(e))
        )

    finally:

        ui_queue.put(
            ("finished", None)
        )


def generate():

    if is_busy:
        return

    question = question_box.get(
        "1.0",
        "end"
    ).strip()

    if not question:

        set_status(
            "Please enter a practice question.",
            YELLOW
        )

        return

    memory_context = get_memory_context()

    set_busy(True)

    replace_text(answer_box, "")
    replace_text(context_box, "")

    set_status(
        "Retrieving knowledge and generating answer...",
        YELLOW
    )

    performance_label.configure(
        text="Measuring performance..."
    )

    worker = threading.Thread(
        target=generation_worker,
        args=(question, memory_context),
        daemon=True
    )

    worker.start()


# ==================================================
# DISPLAY CONTROLS
# ==================================================

def clear_display():

    if is_busy:
        return

    replace_text(transcript_box, "")
    replace_text(question_box, "")
    replace_text(answer_box, "")
    replace_text(context_box, "")

    reset_audio_display()

    set_status(
        "Ready for mock interview practice.",
        GREEN
    )

    performance_label.configure(
        text="Performance metrics will appear here."
    )


def toggle_context():

    global context_visible

    context_visible = not context_visible

    if context_visible:

        context_box.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=12,
            pady=(0, 12)
        )

        context_toggle_btn.configure(
            text="Hide Knowledge Base Context"
        )

    else:

        context_box.grid_remove()

        context_toggle_btn.configure(
            text="Show Knowledge Base Context"
        )


# ==================================================
# LIVE AUDIO DISPLAY
# ==================================================

def update_audio_progress(data):

    remaining = data["remaining"]

    countdown_label.configure(
        text=f"{remaining // 60:02d}:{remaining % 60:02d}"
    )

    recording_progress.set(
        data["progress"]
    )

    volume_meter.set(
        data["level"]
    )

    rms = data["rms"]

    if remaining == 0:

        signal_label.configure(
            text="Recording finished",
            text_color=MUTED
        )

    elif rms >= 100:

        signal_label.configure(
            text="Signal detected",
            text_color=GREEN
        )

        volume_meter.configure(
            progress_color=GREEN
        )

    elif rms >= 15:

        signal_label.configure(
            text="Weak signal",
            text_color=YELLOW
        )

        volume_meter.configure(
            progress_color=YELLOW
        )

    else:

        signal_label.configure(
            text="Very low audio level",
            text_color=MUTED
        )


def update_audio_phase(phase):

    colors = {
        "Recording": RED,
        "Transcribing": YELLOW,
        "Completed": GREEN,
        "Recording error": RED,
        "No speech detected": YELLOW
    }

    audio_phase_label.configure(
        text=phase,
        text_color=colors.get(
            phase,
            MUTED
        )
    )

    if phase == "Recording":

        set_status(
            "Capturing practice audio...",
            RED
        )

    elif phase == "Transcribing":

        countdown_label.configure(
            text="00:00"
        )

        recording_progress.set(1)
        volume_meter.set(0)

        signal_label.configure(
            text="Capture completed",
            text_color=MUTED
        )

        set_status(
            "Sending recorded audio to OpenAI...",
            YELLOW
        )

    elif phase == "Completed":

        recording_progress.set(1)
        volume_meter.set(0)

    elif phase in {
        "Recording error",
        "No speech detected"
    }:

        countdown_label.configure(
            text="00:00"
        )

        recording_progress.set(0)
        volume_meter.set(0)

        signal_label.configure(
            text="Ready to retry",
            text_color=MUTED
        )


# ==================================================
# THREAD-SAFE GUI EVENT PROCESSING
# ==================================================

def process_ui_queue():

    if is_closing:
        return

    try:

        for _ in range(200):

            event, data = ui_queue.get_nowait()

            if event == "audio_progress":

                update_audio_progress(data)

            elif event == "audio_phase":

                update_audio_phase(data)

            elif event == "transcription_time":

                performance_label.configure(
                    text=f"Transcription: {data:.2f}s"
                )

            elif event == "transcript":

                transcript_box.insert(
                    "end",
                    data + "\n"
                )

                transcript_box.see("end")

                replace_text(
                    question_box,
                    data
                )

            elif event == "context":

                replace_text(
                    context_box,
                    data
                )

            elif event == "answer_chunk":

                answer_box.insert(
                    "end",
                    data
                )

                answer_box.see("end")

            elif event == "first_text":

                set_status(
                    "Streaming practice answer...",
                    BLUE
                )

            elif event == "completed_answer":

                question, answer = data

                add_exchange(
                    question,
                    answer
                )

            elif event == "performance":

                performance_label.configure(
                    text=data
                )

            elif event == "status":

                set_status(data, GREEN)

            elif event == "warning":

                set_status(data, YELLOW)

            elif event == "error":

                set_status(
                    f"Error: {data}",
                    RED
                )

            elif event == "finished":

                set_busy(False)

    except queue.Empty:

        pass

    app.after(
        30,
        process_ui_queue
    )


def close_application():

    global is_closing

    is_closing = True

    app.destroy()


app.protocol(
    "WM_DELETE_WINDOW",
    close_application
)


# ==================================================
# MAIN APPLICATION GRID
# ==================================================

app.grid_columnconfigure(0, weight=1)
app.grid_rowconfigure(2, weight=1)


# ==================================================
# HEADER
# ==================================================

header = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

header.grid(
    row=0,
    column=0,
    sticky="ew",
    padx=20,
    pady=(14, 8)
)

header.grid_columnconfigure(0, weight=1)

title_label = ctk.CTkLabel(
    header,
    text="InterviewCopilot AI V2",
    font=("Arial", 25, "bold"),
    text_color=WHITE
)

title_label.grid(
    row=0,
    column=0,
    sticky="w"
)

subtitle_label = ctk.CTkLabel(
    header,
    text="Network Engineering Mock Interview Practice",
    font=("Arial", 12),
    text_color=MUTED
)

subtitle_label.grid(
    row=1,
    column=0,
    sticky="w"
)

architecture_label = ctk.CTkLabel(
    header,
    text="PRACTICE EDITION",
    font=("Arial", 12, "bold"),
    text_color=GREEN
)

architecture_label.grid(
    row=0,
    column=1,
    rowspan=2,
    sticky="e"
)


# ==================================================
# AUDIO CONTROL PANEL
# ==================================================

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

audio_panel.grid_columnconfigure(0, weight=1)

source_row = ctk.CTkFrame(
    audio_panel,
    fg_color="transparent"
)

source_row.grid(
    row=0,
    column=0,
    sticky="ew",
    padx=12,
    pady=(10, 5)
)

source_row.grid_columnconfigure(1, weight=1)

ctk.CTkLabel(
    source_row,
    text="Audio source",
    font=("Arial", 12, "bold")
).grid(
    row=0,
    column=0,
    padx=(0, 10)
)

audio_var = ctk.StringVar(
    value=NO_AUDIO_DEVICE
)

audio_menu = ctk.CTkOptionMenu(
    source_row,
    values=[NO_AUDIO_DEVICE],
    variable=audio_var,
    command=audio_source_changed,
    width=260
)

audio_menu.grid(
    row=0,
    column=1,
    sticky="ew",
    padx=(0, 8)
)

refresh_audio_btn = ctk.CTkButton(
    source_row,
    text="Refresh",
    command=refresh_audio_devices,
    width=80
)

refresh_audio_btn.grid(
    row=0,
    column=2,
    padx=4
)

duration_var = ctk.StringVar(
    value="10 seconds"
)

duration_menu = ctk.CTkOptionMenu(
    source_row,
    values=[
        "5 seconds",
        "10 seconds",
        "15 seconds",
        "20 seconds",
        "30 seconds"
    ],
    variable=duration_var,
    width=110
)

duration_menu.grid(
    row=0,
    column=3,
    padx=4
)

record_btn = ctk.CTkButton(
    source_row,
    text="Record Audio",
    command=start_recording,
    fg_color=BLUE,
    width=120
)

record_btn.grid(
    row=0,
    column=4,
    padx=4
)

clear_btn = ctk.CTkButton(
    source_row,
    text="Clear",
    command=clear_display,
    fg_color="#374151",
    hover_color="#4b5563",
    width=70
)

clear_btn.grid(
    row=0,
    column=5,
    padx=(4, 0)
)

audio_info_label = ctk.CTkLabel(
    audio_panel,
    text="Detecting audio devices...",
    font=("Arial", 11),
    text_color=MUTED
)

audio_info_label.grid(
    row=1,
    column=0,
    sticky="w",
    padx=12
)


# ==================================================
# RECORDING STATUS AND AUDIO METER
# ==================================================

meter_panel = ctk.CTkFrame(
    audio_panel,
    fg_color="transparent"
)

meter_panel.grid(
    row=2,
    column=0,
    sticky="ew",
    padx=12,
    pady=(4, 10)
)

meter_panel.grid_columnconfigure(0, weight=1)
meter_panel.grid_columnconfigure(1, weight=1)

recording_section = ctk.CTkFrame(
    meter_panel,
    fg_color="transparent"
)

recording_section.grid(
    row=0,
    column=0,
    sticky="ew",
    padx=(0, 12)
)

recording_section.grid_columnconfigure(
    0,
    weight=1
)

audio_phase_label = ctk.CTkLabel(
    recording_section,
    text="Idle",
    font=("Arial", 12, "bold"),
    text_color=MUTED
)

audio_phase_label.grid(
    row=0,
    column=0,
    sticky="w"
)

countdown_label = ctk.CTkLabel(
    recording_section,
    text="00:00",
    font=("Arial", 22, "bold")
)

countdown_label.grid(
    row=0,
    column=1,
    sticky="e"
)

recording_progress = ctk.CTkProgressBar(
    recording_section,
    height=8,
    progress_color=BLUE
)

recording_progress.grid(
    row=1,
    column=0,
    columnspan=2,
    sticky="ew",
    pady=(4, 0)
)

recording_progress.set(0)

volume_section = ctk.CTkFrame(
    meter_panel,
    fg_color="transparent"
)

volume_section.grid(
    row=0,
    column=1,
    sticky="ew",
    padx=(12, 0)
)

volume_section.grid_columnconfigure(
    0,
    weight=1
)

ctk.CTkLabel(
    volume_section,
    text="Audio input level",
    font=("Arial", 12, "bold")
).grid(
    row=0,
    column=0,
    sticky="w"
)

signal_label = ctk.CTkLabel(
    volume_section,
    text="Waiting for audio",
    font=("Arial", 11),
    text_color=MUTED
)

signal_label.grid(
    row=0,
    column=1,
    sticky="e"
)

volume_meter = ctk.CTkProgressBar(
    volume_section,
    height=8,
    progress_color=GREEN
)

volume_meter.grid(
    row=1,
    column=0,
    columnspan=2,
    sticky="ew",
    pady=(4, 0)
)

volume_meter.set(0)


# ==================================================
# TWO-COLUMN WORKSPACE
# ==================================================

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
    0,
    weight=2,
    uniform="workspace"
)

workspace.grid_columnconfigure(
    1,
    weight=3,
    uniform="workspace"
)

workspace.grid_rowconfigure(
    0,
    weight=1
)


# ==================================================
# LEFT PANEL
# ==================================================

left_panel = ctk.CTkFrame(
    workspace,
    fg_color=PANEL,
    corner_radius=10
)

left_panel.grid(
    row=0,
    column=0,
    sticky="nsew",
    padx=(0, 6)
)

left_panel.grid_columnconfigure(
    0,
    weight=1
)

left_panel.grid_rowconfigure(
    1,
    weight=3
)

left_panel.grid_rowconfigure(
    3,
    weight=2
)

ctk.CTkLabel(
    left_panel,
    text="Practice Transcript",
    font=("Arial", 15, "bold")
).grid(
    row=0,
    column=0,
    sticky="w",
    padx=12,
    pady=(10, 5)
)

transcript_box = ctk.CTkTextbox(
    left_panel,
    font=("Arial", 14),
    fg_color=INPUT_BG,
    wrap="word",
    height=100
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
    text="Current Practice Question",
    font=("Arial", 15, "bold")
).grid(
    row=2,
    column=0,
    sticky="w",
    padx=12,
    pady=(5, 5)
)

question_box = ctk.CTkTextbox(
    left_panel,
    font=("Arial", 15),
    fg_color=INPUT_BG,
    wrap="word",
    height=80
)

question_box.grid(
    row=3,
    column=0,
    sticky="nsew",
    padx=12,
    pady=(0, 8)
)

generate_btn = ctk.CTkButton(
    left_panel,
    text="Generate Practice Answer",
    command=generate,
    fg_color=BLUE,
    height=40,
    font=("Arial", 14, "bold")
)

generate_btn.grid(
    row=4,
    column=0,
    sticky="ew",
    padx=12,
    pady=(4, 12)
)


# ==================================================
# RIGHT PANEL
# ==================================================

right_panel = ctk.CTkFrame(
    workspace,
    fg_color=PANEL,
    corner_radius=10
)

right_panel.grid(
    row=0,
    column=1,
    sticky="nsew",
    padx=(6, 0)
)

right_panel.grid_columnconfigure(
    0,
    weight=1
)

right_panel.grid_rowconfigure(
    1,
    weight=1
)

ctk.CTkLabel(
    right_panel,
    text="Suggested Practice Answer",
    font=("Arial", 15, "bold")
).grid(
    row=0,
    column=0,
    sticky="w",
    padx=12,
    pady=(10, 5)
)

answer_box = ctk.CTkTextbox(
    right_panel,
    font=("Arial", 17),
    fg_color=INPUT_BG,
    wrap="word",
    height=200
)

answer_box.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=12,
    pady=(0, 12)
)


# ==================================================
# COLLAPSIBLE KNOWLEDGE BASE
# ==================================================

context_panel = ctk.CTkFrame(
    app,
    fg_color=PANEL,
    corner_radius=10
)

context_panel.grid(
    row=3,
    column=0,
    sticky="ew",
    padx=20,
    pady=(0, 5)
)

context_panel.grid_columnconfigure(
    0,
    weight=1
)

context_toggle_btn = ctk.CTkButton(
    context_panel,
    text="Show Knowledge Base Context",
    command=toggle_context,
    fg_color="#374151",
    hover_color="#4b5563",
    height=30
)

context_toggle_btn.grid(
    row=0,
    column=0,
    sticky="ew",
    padx=10,
    pady=8
)

context_box = ctk.CTkTextbox(
    context_panel,
    height=120,
    font=("Arial", 12),
    fg_color=INPUT_BG,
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


# ==================================================
# PERSISTENT STATUS BAR
# ==================================================

footer = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

footer.grid(
    row=4,
    column=0,
    sticky="ew",
    padx=20,
    pady=(2, 10)
)

footer.grid_columnconfigure(
    0,
    weight=1
)

status_label = ctk.CTkLabel(
    footer,
    text="Ready for mock interview practice.",
    font=("Arial", 12),
    text_color=GREEN,
    anchor="w",
    justify="left",
    wraplength=600
)

status_label.grid(
    row=0,
    column=0,
    sticky="w"
)

performance_label = ctk.CTkLabel(
    footer,
    text="Performance metrics will appear here.",
    font=("Arial", 11),
    text_color=MUTED,
    anchor="w"
)

performance_label.grid(
    row=1,
    column=0,
    sticky="w"
)

ctk.CTkLabel(
    footer,
    text="OpenAI Speech | SQLite RAG | Streaming AI",
    font=("Arial", 11),
    text_color=MUTED
).grid(
    row=1,
    column=1,
    sticky="e",
    padx=(10, 0)
)


# ==================================================
# START APPLICATION
# ==================================================

refresh_audio_devices()

app.after(
    30,
    process_ui_queue
)

app.mainloop()