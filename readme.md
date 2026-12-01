# InterviewCopilot AI V3.0

## Overview

InterviewCopilot AI is a private desktop application developed for personal mock interview practice, with a focus on network engineering and IT infrastructure roles.

The application combines real-time speech recognition, semantic question detection, retrieval-augmented generation (RAG), and conversational memory to generate contextual sample answers for learning and interview preparation.

## Objectives

- Improve technical interview preparation
- Reinforce networking fundamentals
- Practise technical troubleshooting scenarios
- Improve verbal communication
- Generate personalised practice answers
- Explore real-time AI application architecture

## V3.0 Features

- Real-time speech transcription
- Microphone and Stereo Mix input selection
- Voice activity detection
- AI-powered semantic question detection
- Automatic mock practice answer generation
- Local SQLite FTS5 knowledge retrieval
- Contextual conversational memory
- Follow-up question resolution
- Duplicate question prevention
- Streaming answer generation
- Session performance monitoring
- Audio input monitoring
- Session reset and error handling
- Manual and automatic practice modes

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Desktop interface | CustomTkinter |
| Speech recognition | gpt-live-transcribe |
| Answer generation | gpt-5.4-mini |
| Semantic detection | gpt-5.4-mini |
| Real-time communication | WebSockets |
| Voice activity detection | WebRTC VAD |
| Audio processing | SoundDevice, NumPy, SciPy |
| Knowledge retrieval | SQLite FTS5 |
| Configuration | Python dotenv |
| Version control | Git and GitHub |

## Application Architecture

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

## Project Structure

    InterviewCopilot-AI/
    |-- main.py
    |-- main_v3.py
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
    |-- knowledge-base/
    |-- data/
    |-- .env
    |-- .gitignore

Personal knowledge-base documents, credentials, local
databases and development backups are excluded from
the current repository contents.

## Installation

Create a Python virtual environment:

    python -m venv venv

Activate the environment:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Create a local .env file containing the required
API credentials and application configuration.

Prepare the private knowledge-base documents and
build the local search index:

    python .\services\index_documents.py

## Running the Application

Launch V3:

    python -u .\main_v3.py

Launch the previous manual-mode application:

    python -u .\main.py

Press F9 to access V3 session monitoring.

## Preliminary Performance Results

| Metric | Observed Result |
|---|---|
| Semantic detection | 1.42 seconds |
| Knowledge retrieval | 8 milliseconds |
| First answer text | 1.09 seconds |
| Complete answer generation | 1.98 seconds |
| Empty transcript rate | 0 percent |
| Reported errors | 0 |
| Reported warnings | 0 |

These preliminary measurements were collected from
two short development sessions. They are not
guaranteed performance benchmarks or complete
end-to-end latency measurements.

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

## Privacy and Responsible Use

This application is intended for personal learning,
consented mock interviews and environments where
AI assistance is explicitly permitted.

Audio and relevant text context are processed by
external AI services. Knowledge-base retrieval is
performed locally using SQLite.

Generated answers are practice examples and may
contain inaccuracies. They must not be treated as
verified personal experience.

## Known Limitations

- Requires internet connectivity and API access
- Performance depends on audio and network quality
- One selected audio source is captured at a time
- Speaker identification is not fully implemented
- Complex conversational questions may be missed
- Duplicate prevention primarily uses text matching
- Extended stability requires further validation

## Project Status

V3.0 feature implementation completed.

Private release preparation in progress.

This project is maintained for personal learning
and experimentation.
