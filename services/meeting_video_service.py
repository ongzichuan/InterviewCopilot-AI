import queue
import threading
import time

from windows_capture import (
    WindowsCapture,
    Frame,
    InternalCaptureControl
)


class MeetingVideoCapture:

    def __init__(self):

        self.frames = queue.Queue(maxsize=1)
        self.capture = None
        self.control = None
        self.running = False
        self.closed = threading.Event()

        self.frame_count = 0
        self.started_at = 0
        self.last_frame_at = 0

        self.error = None
        self.generation = 0

    def clear_frames(self):

        while True:

            try:
                self.frames.get_nowait()

            except queue.Empty:
                break

    def start(self, window_title):

        if self.running:
            return False

        self.clear_frames()
        self.closed.clear()

        self.error = None
        self.frame_count = 0
        self.started_at = time.monotonic()
        self.last_frame_at = 0

        self.generation += 1
        generation = self.generation

        try:

            capture = WindowsCapture(
                cursor_capture=False,
                draw_border=None,
                monitor_index=None,
                window_name=window_title
            )

            @capture.event
            def on_frame_arrived(
                frame: Frame,
                capture_control: InternalCaptureControl
            ):

                if generation != self.generation:
                    return

                if not self.running:
                    return

                try:

                    image = (
                        frame.convert_to_bgr()
                        .frame_buffer.copy()
                    )

                    self.frame_count += 1
                    self.last_frame_at = time.monotonic()

                    try:
                        self.frames.get_nowait()

                    except queue.Empty:
                        pass

                    try:
                        self.frames.put_nowait(image)

                    except queue.Full:
                        pass

                except Exception as e:

                    self.error = str(e)

            @capture.event
            def on_closed():

                if generation == self.generation:

                    self.running = False
                    self.closed.set()

            self.capture = capture
            self.running = True

            self.control = capture.start_free_threaded()

            return True

        except Exception as e:

            self.error = str(e)
            self.running = False
            self.closed.set()

            return False

    def get_frame(self):

        try:
            return self.frames.get_nowait()

        except queue.Empty:
            return None

    def get_statistics(self):

        elapsed = max(
            time.monotonic() - self.started_at,
            0.001
        )

        return {
            "running": self.running,
            "frames": self.frame_count,
            "fps": self.frame_count / elapsed,
            "last_frame_at": self.last_frame_at,
            "error": self.error
        }

    def stop(self):

        self.running = False
        self.generation += 1

        control = self.control
        self.control = None

        try:

            if control is not None:
                control.stop()

        except Exception as e:

            self.error = str(e)

        finally:

            self.capture = None
            self.closed.set()
            self.clear_frames()
