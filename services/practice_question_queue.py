import re
import time
import threading

from queue import Queue, Empty
from datetime import datetime

from services.practice_question_detector import (
    classify_question
)


class PracticeQuestionQueue:

    def __init__(self, duplicate_window=15):

        self.questions = Queue()
        self.duplicate_window = duplicate_window
        self.recent_questions = {}
        self.lock = threading.Lock()

        self.accepted_count = 0
        self.duplicate_count = 0
        self.ignored_count = 0

    def normalize(self, text):

        text = text.lower().strip()

        text = re.sub(
            r"[^\w\s]", " ", text
        )

        text = re.sub(
            r"\s+", " ", text
        )

        return text.strip()

    def submit_transcript(self, transcript):

        result = classify_question(transcript)

        return self.submit_classified(result)

    def submit_classified(self, result):

        with self.lock:

            if not result.get("is_question"):

                self.ignored_count += 1

                return None

            question_text = result.get(
                "text", ""
            ).strip()

            if not question_text:

                self.ignored_count += 1

                return None

            normalized = self.normalize(
                question_text
            )

            now = time.monotonic()

            self.recent_questions = {
                key: timestamp
                for key, timestamp
                in self.recent_questions.items()
                if now - timestamp
                < self.duplicate_window
            }

            if normalized in self.recent_questions:

                self.duplicate_count += 1

                print(
                    "[DUPLICATE IGNORED]",
                    question_text,
                    flush=True
                )

                return None

            self.recent_questions[normalized] = now

            question = {
                "text": question_text,
                "category": result.get(
                    "category", "general"
                ),
                "source": result.get(
                    "source", "keyword"
                ),
                "detection_seconds": result.get(
                    "seconds", 0
                ),
                "timestamp": datetime.now().isoformat(
                    timespec="seconds"
                )
            }

            self.questions.put(question)

            self.accepted_count += 1

            return question

    def get_next_question(self):

        try:

            return self.questions.get_nowait()

        except Empty:

            return None

    def pending_count(self):

        return self.questions.qsize()

    def get_statistics(self):

        with self.lock:

            return {
                "accepted": self.accepted_count,
                "duplicates": self.duplicate_count,
                "ignored": self.ignored_count,
                "pending": self.questions.qsize()
            }

    def clear(self):

        with self.lock:

            while True:

                try:

                    self.questions.get_nowait()

                except Empty:

                    break

            self.recent_questions.clear()

            self.accepted_count = 0
            self.duplicate_count = 0
            self.ignored_count = 0
