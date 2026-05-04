import json
import os
from datetime import datetime
import threading
import sys  # Used for printing error messages to stderr

class HistoryStorage:
    """
    Manages the persistent storage of clipboard history items in a JSON flat-file database.

    Each history item is a dictionary with at least 'text' and 'timestamp' fields.
    Handles loading, saving, adding, retrieving, deleting, and clearing history items,
    along with enforcing a maximum history size.
    """

    def __init__(self, file_path: str, max_size: int = 100):
        """
        Initializes the HistoryStorage.

        Args:
            file_path (str): The absolute path to the JSON file where history will be stored.
            max_size (int): The maximum number of history items to keep. If history exceeds
                            this size, the oldest items are removed. Must be non-negative.
        
        Raises:
            ValueError: If file_path is invalid or max_size is negative.
        """
        if not isinstance(file_path, str) or not file_path.strip():
            raise ValueError("file_path must be a non-empty string.")
        if not isinstance(max_size, int) or max_size < 0:
            raise ValueError("max_size must be a non-negative integer.")

        self.file_path = os.path.abspath(file_path)
        self.max_size = max_size
        self._history: list[dict] = []
        self._lock = threading.Lock() # Protects _history list for thread-safety

        self._load_history()

    def _load_history(self) -> None:
        """
        Loads the history items from the configured JSON file.
        If the file does not exist, is empty, or contains invalid JSON, the history
        is initialized as empty and an error message is printed to stderr.
        """
        with self._lock:
            if not os.path.exists(self.file_path):
                self._history = []
                return

            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        # Basic validation for item structure: ensure it's a dict with 'text' and 'timestamp'
                        self._history = [
                            item for item in data
                            if isinstance(item, dict) and "text" in item and "timestamp" in item
                        ]
                    else:
                        self._history = [] # Not a list, treat as empty
                        print(f"ClipVault: Warning: History file {self.file_path} contains non-list data. Initializing empty history.", file=sys.stderr)
            except (json.JSONDecodeError, FileNotFoundError, IOError, OSError) as e:
                # Catch various file and JSON parsing errors
                print(f"ClipVault: Error loading history from {self.file_path}: {e}. Initializing empty history.", file=sys.stderr)
                self._history = []
            finally:
                # Ensure history size limit is applied even during loading,
                # in case a previously saved file exceeded the *new* max_size or was corrupted.
                self._enforce_size_limit()

    def _save_history(self) -> None:
        """
        Saves the current history items to the configured JSON file.
        Ensures the directory for the file exists. Prints an error message to stderr
        if saving fails.
        """
        with self._lock:
            try:
                # Ensure the directory structure for the file_path exists
                os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
                with open(self.file_path, 'w', encoding='utf-8') as f:
                    # Use indent for readability and ensure_ascii=False for proper Unicode support
                    json.dump(self._history, f, indent=4, ensure_ascii=False)
            except (IOError, OSError) as e:
                print(f"ClipVault: Error saving history to {self.file_path}: {e}", file=sys.stderr)

    def _enforce_size_limit(self) -> None:
        """
        Ensures the history does not exceed the maximum size.
        Removes the oldest items if the limit is exceeded.
        This method must be called while holding the `_lock`.
        """
        if self.max_size == 0:
            self._history = []
            return

        if len(self._history) > self.max_size:
            # Remove oldest items (from the beginning of the list)
            self._history = self._history[-self.max_size:]

    def add_item(self, text: str) -> None:
        """
        Adds a new clipboard item to the history.
        The item includes the text content and a timestamp of when it was added.
        History size limit is enforced after adding, and the history is saved.

        Args:
            text (str): The clipboard content to save.

        Raises:
            TypeError: If the text is not a string.
        """
        if not isinstance(text, str):
            raise TypeError("Text must be a string.")

        with self._lock:
            new_item = {
                "text": text,
                "timestamp": datetime.now().isoformat() # ISO 8601 format for easy parsing
            }
            self._history.append(new_item)
            self._enforce_size_limit()
            self._save_history()

    def get_all_items(self) -> list[dict]:
        """
        Returns a shallow copy of all history items.
        Modifying the returned list or its dictionaries will not affect the
        internal state of the HistoryStorage without subsequent calls to `add_item`
        or `update_item_text`.

        Returns:
            list[dict]: A list of history item dictionaries.
        """
        with self._lock:
            return list(self._history) # Return a copy to prevent external modification

    def get_item(self, index: int) -> dict | None:
        """
        Retrieves a specific history item by its 0-based index.

        Args:
            index (int): The 0-based index of the item to retrieve.

        Returns:
            dict | None: The history item dictionary, or None if the index is out of bounds.
        """
        with self._lock:
            if 0 <= index < len(self._history):
                return self._history[index]
            return None

    def delete_item(self, index: int) -> bool:
        """
        Deletes a history item by its 0-based index.
        The history is saved after deletion.

        Args:
            index (int): The 0-based index of the item to delete.

        Returns:
            bool: True if the item was successfully deleted, False otherwise (e.g., index out of bounds).
        """
        with self._lock:
            if 0 <= index < len(self._history):
                del self._history[index]
                self._save_history()
                return True
            return False

    def clear_history(self) -> None:
        """
        Clears all items from the history.
        The empty history is immediately saved.
        """
        with self._lock:
            self._history = []
            self._save_history()

    def update_item_text(self, index: int, new_text: str) -> bool:
        """
        Updates the text content of an existing history item.
        The history is saved after the update.

        Args:
            index (int): The 0-based index of the item to update.
            new_text (str): The new text content for the item.

        Returns:
            bool: True if the item was successfully updated, False otherwise (e.g., index out of bounds).

        Raises:
            TypeError: If the new_text is not a string.
        """
        if not isinstance(new_text, str):
            raise TypeError("New text must be a string.")

        with self._lock:
            if 0 <= index < len(self._history):
                self._history[index]["text"] = new_text
                # Optionally, update the timestamp as well:
                # self._history[index]["timestamp"] = datetime.now().isoformat()
                self._save_history()
                return True
            return False

    def get_size(self) -> int:
        """
        Returns the current number of items in the history.
        """
        with self._lock:
            return len(self._history)

    def set_max_size(self, new_max_size: int) -> None:
        """
        Sets a new maximum history size and enforces it immediately.
        The history is saved if its contents change due to the new size limit.

        Args:
            new_max_size (int): The new maximum number of items. Must be non-negative.

        Raises:
            ValueError: If new_max_size is negative.
        """
        if not isinstance(new_max_size, int) or new_max_size < 0:
            raise ValueError("new_max_size must be a non-negative integer.")

        with self._lock:
            if new_max_size == self.max_size:
                return # No change needed

            self.max_size = new_max_size
            original_len = len(self._history)
            self._enforce_size_limit()
            # Only save if the history was actually truncated or size was 0 previously
            if len(self._history) != original_len or new_max_size == 0:
                self._save_history()

    def get_file_path(self) -> str:
        """
        Returns the absolute path to the history storage file.
        """
        return self.file_path