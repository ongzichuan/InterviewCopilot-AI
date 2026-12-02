# InterviewCopilot AI V3.1

## Overview

InterviewCopilot AI is a private Windows desktop application developed for personal mock interview practice, with a focus on network engineering and IT infrastructure roles.

The application combines real-time speech recognition, semantic question detection, retrieval-augmented generation (RAG), conversational memory and integrated meeting video capture within a unified desktop interface.

V3.1 introduces an integrated meeting workspace while retaining the existing V3.0 AI architecture.

## Objectives

- Improve technical interview preparation
- Reinforce networking fundamentals
- Practise technical troubleshooting scenarios
- Improve verbal communication
- Generate personalised practice answers
- Explore real-time AI application architecture
- Integrate video, audio and AI services within one application

## Core Features

### Speech and Audio

- Real-time speech transcription
- Microphone and Stereo Mix input selection
- Voice activity detection
- Audio level monitoring
- Independent audio session controls

### AI Processing

- Semantic question detection
- Automatic mock practice answer generation
- Manual question review
- Local SQLite FTS5 knowledge retrieval
- Contextual conversational memory
- Follow-up question resolution
- Duplicate question prevention
- Streaming answer generation

### Meeting Video Integration

- Windows Graphics Capture
- Meeting window detection
- Microsoft Teams meeting preview
- Zoom window detection support
- Independent video start and stop controls
- Aspect-ratio-preserving video scaling
- Latest-frame queue for bounded frame buffering
- Local, in-memory video processing

### Desktop Interface

- Integrated meeting workspace
- Live meeting video panel
- Real-time transcript panel
- Detected question display
- Streaming AI response panel
- Adjustable answer font size
- Adjustable workspace proportions
- Video height presets
- Collapsible transcript panel
- Independent auto-scroll controls
- Dark and light theme selection
- Full-screen mode
- Session performance monitoring

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Operating system | Windows |
| Desktop interface | CustomTkinter, Tkinter |
| Speech recognition | gpt-live-transcribe |
| Answer generation | gpt-5.4-mini |
| Semantic detection | gpt-5.4-mini |
| Real-time communication | WebSockets |
| Voice activity detection | WebRTC VAD |
| Audio processing | SoundDevice, NumPy, SciPy |
| Knowledge retrieval | SQLite FTS5 |
| Meeting window detection | PyWin32 |
| Video capture | Windows Graphics Capture |
| Image processing | OpenCV, Pillow |
| Configuration | Python dotenv |
| Version control | Git and GitHub |

## Application Architecture

### Audio and AI Pipeline

    Audio Input
        |
        v
    Audio Processing
        |
        v
    Voice Activity Detection
        |
        v
    Real-Time Speech Transcription
        |
        v
    Semantic Question Detection
        |
        v
    Duplicate Prevention
        |
        v
    Question Queue
        |
        v
    SQLite Knowledge Retrieval
        |
        v
    Conversational Memory
        |
        v
    AI Answer Generation
        |
        v
    Streaming Desktop Interface

### Video Pipeline

    Teams / Zoom Meeting Window
        |
        v
    Windows Window Detection
        |
        v
    Windows Graphics Capture
        |
        v
    Latest-Frame Queue
        |
        v
    OpenCV Image Processing
        |
        v
    Pillow / Tkinter Rendering
        |
        v
    Integrated Meeting Preview

The audio and video pipelines operate independently and share the same desktop workspace.

## Project Structure

    InterviewCopilot-AI/
    |-- main.py
    |-- main_v3.py
    |-- main_v3_1.py
    |-- requirements.txt
    |-- readme.md
    |-- services/
    |   |-- index_documents.py
    |   |-- memory_service.py
    |   |-- openai_service.py
    |   |-- rag_service.py
    |   |-- speech_service.py
    |   |-- practice_audio_capture.py
    |   |-- practice_pipeline.py
    |   |-- practice_question_detector.py
    |   |-- practice_question_queue.py
    |   |-- semantic_question_detector.py
    |   |-- session_monitor.py
    |   |-- meeting_window_service.py
    |   |-- meeting_video_service.py
    |   |-- meeting_video_panel.py
    |-- knowledge-base/
    |-- data/
    |-- .env
    |-- .gitignore

Personal knowledge-base documents, credentials, local databases, temporary recordings and development backups are excluded from the tracked repository contents.

## Installation

Create a Python virtual environment:

    python -m venv venv

Activate the environment:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Verify dependencies:

    python -m pip check

Create a local .env file containing the required API credentials and application configuration.

Prepare the private knowledge-base documents and build the local search index:

    python .\services\index_documents.py

## Running the Application

Launch V3.1:

    python -u .\main_v3_1.py

Launch the previous V3.0 application:

    python -u .\main_v3.py

Launch the previous manual-mode application:

    python -u .\main.py

## Keyboard Shortcuts

| Shortcut | Function |
|---|---|
| F9 | Session performance monitor |
| F11 | Toggle full-screen mode |
| Escape | Exit full-screen mode |

## Application Workflow

1. Open a supported meeting application.
2. Launch InterviewCopilot AI V3.1.
3. Select the appropriate audio input.
4. Confirm session consent and permission for AI assistance.
5. Refresh and select the meeting window.
6. Start the meeting video preview.
7. Start live audio transcription.
8. Select manual or automatic practice mode.
9. Review detected questions and generated practice answers.
10. Stop the audio and video services when the session ends.

## Preliminary V3.0 Performance Results

| Metric | Observed Result |
|---|---|
| Semantic detection | 1.42 seconds |
| Knowledge retrieval | 8 milliseconds |
| First answer text | 1.09 seconds |
| Complete answer generation | 1.98 seconds |
| Empty transcript rate | 0 percent |
| Reported errors | 0 |
| Reported warnings | 0 |

These preliminary measurements were collected from two short V3.0 development sessions.

They are not guaranteed performance benchmarks or complete end-to-end latency measurements.

Quantitative V3.1 CPU, memory, video frame rate and combined pipeline performance benchmarks remain to be established.

## Version History

### V1.0

- Azure Speech recognition
- Azure AI Search knowledge retrieval
- Desktop interface
- AI answer generation
- Conversation memory

### V2.0

- OpenAI speech recognition
- Local SQLite knowledge retrieval
- Updated networking knowledge base
- Improved answer generation prompts
- Streaming answers
- Audio device selection
- Performance measurements

### V3.0

- Real-time speech recognition
- Voice activity detection
- Semantic question classification
- Automatic mock practice workflow
- Contextual follow-up resolution
- Duplicate prevention
- Session monitoring
- Improved session recovery

### V3.1

- Windows Graphics Capture integration
- Meeting window detection
- Integrated meeting video preview
- Independent audio and video controls
- Redesigned desktop workspace
- Adjustable video and response panels
- Collapsible transcript
- Independent auto-scroll controls
- Adjustable answer font size
- Dark and light theme selection
- Full-screen mode
- Retained V3.0 backend architecture

## Privacy and Responsible Use

This application is intended for personal learning, consented mock interviews and environments where AI assistance is explicitly permitted.

Audio and relevant text context are processed by external AI services. Knowledge-base retrieval is performed locally using SQLite.

Meeting video frames are processed locally in memory and are not intentionally recorded or transmitted to the AI services by the video pipeline.

Generated answers are practice examples and may contain inaccuracies. They must not be treated as verified personal experience.

## Known Limitations

- Windows-specific video capture implementation
- Requires internet connectivity and API access
- Performance depends on audio, hardware and network quality
- One selected audio source is captured at a time
- Speaker identification is not fully implemented
- Complex conversational questions may be missed
- Duplicate prevention primarily uses text matching
- Meeting preview is view-only
- Meeting controls remain within Teams or Zoom
- Minimized or closed meeting windows may interrupt capture
- Zoom video compatibility requires further validation
- Extended stability and quantitative V3.1 performance require further validation

## Project Status

V3.1 feature implementation completed.

Private release preparation completed, pending Git publication.

Previous V2 and V3 application entry points are retained for compatibility.

This project is maintained for personal learning and experimentation.
