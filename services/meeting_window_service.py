import win32gui
import win32process
import win32api
import win32con


def get_process_name(hwnd):

    handle = None

    try:
        _, pid = win32process.GetWindowThreadProcessId(hwnd)

        handle = win32api.OpenProcess(
            0x1000, False, pid
        )

        return win32process.GetModuleFileNameEx(
            handle, 0
        ).split("\\")[-1]

    except Exception:
        return "Unknown"

    finally:
        if handle:
            win32api.CloseHandle(handle)


def get_available_windows():

    windows = []

    def callback(hwnd, extra):

        if not win32gui.IsWindowVisible(hwnd):
            return True

        title = win32gui.GetWindowText(hwnd).strip()

        if not title:
            return True

        left, top, right, bottom = win32gui.GetWindowRect(hwnd)

        width = right - left
        height = bottom - top

        if width < 200 or height < 150:
            return True

        process = get_process_name(hwnd)

        windows.append({
            "hwnd": hwnd,
            "title": title,
            "process": process,
            "width": width,
            "height": height,
            "minimized": bool(win32gui.IsIconic(hwnd))
        })

        return True

    win32gui.EnumWindows(callback, None)

    return windows


def get_meeting_windows():

    results = []

    for window in get_available_windows():

        title = window["title"].lower()
        process = window["process"].lower()

        if (
            "teams" in title
            or "teams" in process
            or "zoom" in title
            or "zoom" in process
        ):
            results.append(window)

    return results
