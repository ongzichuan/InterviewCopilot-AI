import threading

buffer_text = ""
buffer_timer = None


def add_text(text):

    global buffer_text

    if buffer_text:
        buffer_text += " "

    buffer_text += text


def get_buffer():

    global buffer_text

    return buffer_text.strip()


def clear_buffer():

    global buffer_text

    buffer_text = ""


def cancel_timer():

    global buffer_timer

    if buffer_timer:
        buffer_timer.cancel()


def start_timer(seconds, callback):

    global buffer_timer

    cancel_timer()

    buffer_timer = threading.Timer(
        seconds,
        callback
    )

    buffer_timer.start()