import time
import threading

from collections import deque


class SessionMonitor:

    def __init__(self):

        self.lock = threading.RLock()

        self.reset()

    def reset(self):

        with self.lock:

            self.started = None
            self.ended = None

            self.speech_segments = 0
            self.completed_transcripts = 0
            self.empty_transcripts = 0
            self.valid_transcripts = 0

            self.semantic_calls = 0
            self.semantic_fallbacks = 0

            self.detected_questions = 0
            self.ignored_conversations = 0

            self.answers_completed = 0

            self.errors = 0
            self.warnings = 0

            self.semantic_times = deque(maxlen=1000)
            self.rag_times = deque(maxlen=1000)
            self.first_text_times = deque(maxlen=1000)
            self.answer_times = deque(maxlen=1000)

    def record(self, event, data=None):

        with self.lock:

            if event == "started":

                self.started = time.monotonic()
                self.ended = None

            elif event == "stopped":

                self.ended = time.monotonic()

            elif event == "speech_started":

                self.speech_segments += 1

            elif event == "transcript_completed":

                self.completed_transcripts += 1

                transcript = data.get(
                    "text", ""
                ).strip()

                if transcript:

                    self.valid_transcripts += 1

                else:

                    self.empty_transcripts += 1

            elif event == "semantic_result":

                result = data["result"]

                self.semantic_calls += 1

                self.semantic_times.append(
                    result.get("seconds", 0)
                )

                if result.get("source") == "keyword_fallback":

                    self.semantic_fallbacks += 1

                if result.get("is_question"):

                    self.detected_questions += 1

                else:

                    self.ignored_conversations += 1

            elif event == "answer_retrieval":

                self.rag_times.append(float(data))

            elif event == "answer_first_text":

                self.first_text_times.append(float(data))

            elif event == "answer_completed":

                self.answers_completed += 1

                self.answer_times.append(
                    data["total_seconds"]
                )

            elif event in (
                "error",
                "semantic_error",
                "answer_error"
            ):

                self.errors += 1

            elif event == "warning":

                self.warnings += 1

    @staticmethod
    def average(values):

        if not values:
            return 0.0

        return sum(values) / len(values)

    def snapshot(self):

        with self.lock:

            duration = 0

            if self.started is not None:

                end = (
                    self.ended
                    if self.ended is not None
                    else time.monotonic()
                )

                duration = end - self.started

            empty_rate = 0

            if self.completed_transcripts:

                empty_rate = (
                    self.empty_transcripts
                    / self.completed_transcripts
                    * 100
                )

            return {
                "duration": duration,
                "speech_segments": self.speech_segments,
                "completed_transcripts": self.completed_transcripts,
                "valid_transcripts": self.valid_transcripts,
                "empty_transcripts": self.empty_transcripts,
                "empty_rate": empty_rate,
                "semantic_calls": self.semantic_calls,
                "semantic_fallbacks": self.semantic_fallbacks,
                "detected_questions": self.detected_questions,
                "ignored_conversations": self.ignored_conversations,
                "answers_completed": self.answers_completed,
                "semantic_average": self.average(
                    self.semantic_times
                ),
                "rag_average": self.average(
                    self.rag_times
                ),
                "first_text_average": self.average(
                    self.first_text_times
                ),
                "answer_average": self.average(
                    self.answer_times
                ),
                "errors": self.errors,
                "warnings": self.warnings
            }

    def report(self):

        s = self.snapshot()

        minutes, seconds = divmod(
            int(s["duration"]), 60
        )

        lines = [
            "=" * 55,
            "INTERVIEWCOPILOT V3 - SESSION REPORT",
            "=" * 55,
            f"Session duration: {minutes:02d}:{seconds:02d}",
            "",
            "AUDIO AND TRANSCRIPTION",
            f'Speech segments: {s["speech_segments"]}',
            f'Completed transcripts: {s["completed_transcripts"]}',
            f'Valid transcripts: {s["valid_transcripts"]}',
            f'Empty transcripts: {s["empty_transcripts"]}',
            f'Empty transcript rate: {s["empty_rate"]:.1f}%',
            "",
            "SEMANTIC DETECTION",
            f'Semantic calls: {s["semantic_calls"]}',
            f'Keyword fallbacks: {s["semantic_fallbacks"]}',
            f'Detected questions: {s["detected_questions"]}',
            f'Ignored conversations: {s["ignored_conversations"]}',
            f'Average detection: {s["semantic_average"]:.2f}s',
            "",
            "ANSWER GENERATION",
            f'Answers completed: {s["answers_completed"]}',
            f'Average RAG: {s["rag_average"] * 1000:.1f}ms',
            f'Average first text: {s["first_text_average"]:.2f}s',
            f'Average total answer: {s["answer_average"]:.2f}s',
            "",
            "RELIABILITY",
            f'Errors: {s["errors"]}',
            f'Warnings: {s["warnings"]}',
            "=" * 55
        ]

        return "\n".join(lines)
