"""Windows Notepad automation for Cognivex AI.

PUSL3205 - Lab 06 - Part A

Uses a dedicated text document to avoid modifying existing files.
"""

import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

import pyautogui
import pygetwindow as gw

from langchain_core.tools import tool


PROJECT_ROOT = Path(__file__).resolve().parents[3]
OUTPUT_DIRECTORY = PROJECT_ROOT / "data" / "generated"


def find_notepad_windows():
    """Return visible Notepad windows."""
    return [
        window
        for window in gw.getWindowsWithTitle("Notepad")
        if window.visible
        and (
            window.title.strip().casefold() == "notepad"
            or window.title.strip().casefold().endswith(" - notepad")
        )
    ]


def matches_document(window, filename):
    """Check whether a window displays the dedicated document."""
    title = window.title.strip().lstrip("*").strip()
    return title.casefold() == f"{filename} - Notepad".casefold()


@tool
def write_to_notepad(text: str) -> str:
    """Open a dedicated Notepad document, type text, save and verify it."""

    if sys.platform != "win32":
        return "Error: Notepad automation requires Windows."

    if not text or not text.strip():
        return "Error: Text cannot be empty."

    if len(text) > 2000:
        return "Error: Text exceeds the 2000-character limit."

    if any(not (32 <= ord(char) <= 126) for char in text):
        return "Error: Only printable ASCII text is supported."

    try:
        OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

        filename = f"notepad_{uuid4().hex[:12]}.txt"
        target = OUTPUT_DIRECTORY / filename

        # Exclusive creation prevents overwriting existing documents.
        with target.open("x", encoding="utf-8"):
            pass

        subprocess.Popen(["notepad.exe", str(target)])

        deadline = time.monotonic() + 15
        previous_handle = None
        stable_count = 0

        while time.monotonic() < deadline:
            windows = [
                window
                for window in find_notepad_windows()
                if matches_document(window, filename)
            ]

            if len(windows) == 1:
                handle = windows[0]._hWnd

                if handle == previous_handle:
                    stable_count += 1
                else:
                    previous_handle = handle
                    stable_count = 1

                if stable_count >= 4:
                    break
            else:
                previous_handle = None
                stable_count = 0

            time.sleep(0.5)

        if stable_count < 4:
            return "Error: Dedicated Notepad window did not stabilize."

        window = windows[0]

        if window.isMinimized:
            window.restore()

        window.activate()
        time.sleep(0.5)

        def target_is_active():
            return (
                window.isActive
                and matches_document(window, filename)
            )

        if not target_is_active():
            return "Error: Unable to activate the target document."

        if target.stat().st_size != 0:
            return "Error: Target document is not empty."

        for character in text:
            if not target_is_active():
                return "Error: Target window changed. Typing stopped."

            pyautogui.write(character, interval=0.03)

        if not target_is_active():
            return "Error: Target window changed before saving."

        pyautogui.hotkey("ctrl", "s")

        deadline = time.monotonic() + 5

        while time.monotonic() < deadline:
            saved_text = target.read_text(encoding="utf-8-sig")

            if saved_text == text:
                return (
                    f"Text entered and verified in Notepad: {text}\n"
                    f"Saved document: {target}"
                )

            time.sleep(0.25)

        return "Error: Saved document content verification failed."

    except pyautogui.FailSafeException:
        return "Error: Notepad automation cancelled by failsafe."

    except Exception as exc:
        return f"Error: Notepad automation failed: {exc}"


if __name__ == "__main__":
    print(write_to_notepad.invoke({"text": "Hello Students"}))
