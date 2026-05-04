import pyperclip
import sys

def get_clipboard_content() -> str:
    """
    Retrieves the current text content from the system clipboard.

    This function attempts to access the system clipboard using the pyperclip library.
    It handles potential errors if the clipboard cannot be accessed (e.g., in
    environments without a display server or if a suitable backend is not found).

    Returns:
        str: The text content of the clipboard. Returns an empty string
             if the clipboard is empty or cannot be accessed due to an error.
    """
    try:
        content = pyperclip.paste()
        return content
    except pyperclip.PyperclipException as e:
        # This exception is raised by pyperclip if it cannot find a copy/paste mechanism
        # on the current system (e.g., no X server on Linux, or other environment issues).
        print(f"ClipVault Error: Could not access system clipboard to get content. "
              f"Please ensure a copy/paste mechanism is available (e.g., xclip/xsel on Linux) or install necessary backend. Details: {e}", file=sys.stderr)
        return ""
    except Exception as e:
        # Catch any other unexpected errors during clipboard access.
        print(f"ClipVault Error: An unexpected error occurred while getting clipboard content: {e}", file=sys.stderr)
        return ""

def set_clipboard_content(text: str):
    """
    Sets the given text content to the system clipboard.

    This function attempts to set text to the system clipboard using the pyperclip library.
    It handles potential errors if the clipboard cannot be accessed.

    Args:
        text (str): The text content to set to the clipboard.
    """
    try:
        pyperclip.copy(text)
    except pyperclip.PyperclipException as e:
        # This exception is raised by pyperclip if it cannot find a copy/paste mechanism
        # on the current system.
        print(f"ClipVault Error: Could not access system clipboard to set content. "
              f"Please ensure a copy/paste mechanism is available (e.g., xclip/xsel on Linux) or install necessary backend. Details: {e}", file=sys.stderr)
    except Exception as e:
        # Catch any other unexpected errors during clipboard access.
        print(f"ClipVault Error: An unexpected error occurred while setting clipboard content: {e}", file=sys.stderr)