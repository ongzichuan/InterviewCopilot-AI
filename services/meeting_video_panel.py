import time
import tkinter as tk

import customtkinter as ctk
import cv2
from PIL import Image, ImageTk

from services.meeting_window_service import get_meeting_windows
from services.meeting_video_service import MeetingVideoCapture


class MeetingVideoPanel(ctk.CTkFrame):

    def __init__(self, master, consent_check):

        super().__init__(
            master,
            fg_color="#1f2937",
            corner_radius=10
        )

        self.consent_check = consent_check
        self.capture = MeetingVideoCapture()
        self.windows = {}
        self.active = False
        self.photo = None
        self.after_id = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        controls = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        controls.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=8,
            pady=8
        )

        controls.grid_columnconfigure(0, weight=1)

        self.window_menu = ctk.CTkOptionMenu(
            controls,
            values=["No meeting detected"]
        )

        self.window_menu.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=3
        )

        self.refresh_button = ctk.CTkButton(
            controls,
            text="Refresh",
            width=65,
            command=self.refresh_windows
        )

        self.refresh_button.grid(
            row=0,
            column=1,
            padx=3
        )

        self.start_button = ctk.CTkButton(
            controls,
            text="Start Video",
            width=85,
            fg_color="#166534",
            command=self.start_video
        )

        self.start_button.grid(
            row=0,
            column=2,
            padx=3
        )

        self.stop_button = ctk.CTkButton(
            controls,
            text="Stop",
            width=55,
            fg_color="#dc2626",
            state="disabled",
            command=self.stop_video
        )

        self.stop_button.grid(
            row=0,
            column=3,
            padx=3
        )

        self.status = ctk.CTkLabel(
            self,
            text="Video idle",
            text_color="#9ca3af",
            font=("Arial", 11)
        )

        self.status.grid(
            row=1,
            column=0,
            sticky="w",
            padx=12
        )

        self.canvas = tk.Canvas(
            self,
            background="#0f172a",
            highlightthickness=0,
            width=320,
            height=180
        )

        self.canvas.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self.image_item = self.canvas.create_image(
            0, 0,
            anchor="center"
        )

        self.placeholder = self.canvas.create_text(
            160, 90,
            text="Teams / Zoom Meeting Preview",
            fill="#9ca3af",
            font=("Arial", 13)
        )

        self.refresh_windows()


    def refresh_windows(self):

        if self.active:
            return

        try:

            windows = get_meeting_windows()
            self.windows.clear()

            for index, window in enumerate(windows, 1):

                title = window["title"]

                label = f"{index}. {title[:65]}"

                self.windows[label] = window

            labels = list(self.windows.keys())

            if labels:

                self.window_menu.configure(
                    values=labels,
                    state="normal"
                )

                self.window_menu.set(labels[0])

                self.start_button.configure(
                    state="normal"
                )

                self.status.configure(
                    text=f"{len(labels)} meeting window(s) found"
                )

            else:

                self.window_menu.configure(
                    values=["No meeting detected"],
                    state="disabled"
                )

                self.window_menu.set(
                    "No meeting detected"
                )

                self.start_button.configure(
                    state="disabled"
                )

                self.status.configure(
                    text="Open Teams or Zoom and refresh."
                )

        except Exception as e:

            self.status.configure(
                text=f"Detection error: {e}",
                text_color="#f87171"
            )


    def start_video(self):

        if self.active:
            return

        if not self.consent_check():

            self.status.configure(
                text="Confirm session consent first.",
                text_color="#f87171"
            )

            return

        selected = self.windows.get(
            self.window_menu.get()
        )

        if selected is None:
            return

        if not self.capture.start(selected["title"]):

            self.status.configure(
                text=f"Capture error: {self.capture.error}",
                text_color="#f87171"
            )

            return

        self.active = True

        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.refresh_button.configure(state="disabled")
        self.window_menu.configure(state="disabled")

        self.status.configure(
            text="Connecting video...",
            text_color="#22c55e"
        )

        self.update_video()


    def update_video(self):

        self.after_id = None

        if not self.active:
            return

        if not self.consent_check():

            self.stop_video()
            return

        stats = self.capture.get_statistics()

        if not stats["running"]:

            error = stats["error"]

            self.stop_video()

            self.status.configure(
                text=error or "Meeting capture closed.",
                text_color="#f87171"
            )

            return

        frame = self.capture.get_frame()

        if frame is not None:

            width = max(self.canvas.winfo_width(), 1)
            height = max(self.canvas.winfo_height(), 1)

            source_height, source_width = frame.shape[:2]

            scale = min(
                width / source_width,
                height / source_height
            )

            target_width = max(
                1, int(source_width * scale)
            )

            target_height = max(
                1, int(source_height * scale)
            )

            resized = cv2.resize(
                frame,
                (target_width, target_height),
                interpolation=cv2.INTER_AREA
            )

            rgb = cv2.cvtColor(
                resized,
                cv2.COLOR_BGR2RGB
            )

            self.photo = ImageTk.PhotoImage(
                Image.fromarray(rgb),
                master=self.canvas
            )

            self.canvas.coords(
                self.image_item,
                width // 2,
                height // 2
            )

            self.canvas.itemconfigure(
                self.image_item,
                image=self.photo
            )

            self.canvas.itemconfigure(
                self.placeholder,
                state="hidden"
            )

        last_frame = stats["last_frame_at"]

        if last_frame and time.monotonic() - last_frame < 2:

            self.status.configure(
                text=f"VIDEO LIVE | Capture FPS: {stats['fps']:.1f}",
                text_color="#22c55e"
            )

        else:

            self.status.configure(
                text="Waiting for video frames...",
                text_color="#9ca3af"
            )

        self.after_id = self.after(
            66,
            self.update_video
        )


    def stop_video(self):

        self.active = False

        if self.after_id is not None:

            self.after_cancel(self.after_id)
            self.after_id = None

        self.capture.stop()

        self.canvas.itemconfigure(
            self.image_item,
            image=""
        )

        self.photo = None

        self.canvas.coords(
            self.placeholder,
            self.canvas.winfo_width() // 2,
            self.canvas.winfo_height() // 2
        )

        self.canvas.itemconfigure(
            self.placeholder,
            state="normal"
        )

        self.stop_button.configure(state="disabled")
        self.refresh_button.configure(state="normal")

        self.status.configure(
            text="Video stopped",
            text_color="#9ca3af"
        )

        self.refresh_windows()


    def shutdown(self):

        self.active = False

        if self.after_id is not None:

            self.after_cancel(self.after_id)
            self.after_id = None

        self.capture.stop()
