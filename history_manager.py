import json
import os
from datetime import datetime
import uuid

class HistoryManager:
    """
    Manages the persistent history of clipboard entries for ClipVault.

    Stores clipboard content with timestamps in a local JSON flat-file database.
    Provides functionalities to add, retrieve, search, and manage history entries,
    including enforcing a maximum history size.
    """

    def __init__(self, db_path: str, max_items: int = 100):
        """
        Initializes the HistoryManager.

        Args:
            db_path (str): The full path to the JSON database file.
                           Supports user home directory expansion (e.g., '~/clipvault/history.json').
            max_items (int): The maximum number of history items to store.
                             When this limit is exceeded, the oldest entries are removed.
                             Must be a positive integer.
        Raises:
            ValueError: If max_items is not a positive integer.
        """
        if not isinstance(max_items, int) or max_items <= 0:
            raise ValueError("max_items must be a positive integer.")

        self.db_path = os.path.expanduser(db_path)
        self.max_items = max_items
        self._history: list[dict] = []

        # Ensure the directory for the database file exists
        db_dir = os.path.dirname(self.db_path)
        if db_dir: # Only create if there's a directory path (not just a file in current dir)
            os.makedirs(db_dir, exist_ok=True)
        
        self._load_history()

    def _load_history(self):
        """
        Loads the history from the JSON database file.
        Initializes an empty history if the file does not exist or is invalid.
        """
        if not os.path.exists(self.db_path):
            self._history = []
            return

        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                loaded_data = json.load(f)
            
            if isinstance(loaded_data, list):
                self._history = loaded_data
                # Ensure history doesn't exceed max_items upon loading
                if len(self._history) > self.max_items:
                    self._history = self._history[:self.max_items]
                    self._save_history() # Save trimmed history immediately
            else:
                self._history = [] # Corrupted structure
                # In a full production app, this would log a warning.
        except json.JSONDecodeError:
            self._history = [] # Corrupted JSON content
            # In a full production app, this would log a warning.
        except IOError as e:
            self._history = [] # General file I/O error
            # In a full production app, this would log an error.

    def _save_history(self):
        """
        Saves the current history to the JSON database file.
        """
        try:
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(self._history, f, indent=4, ensure_ascii=False)
        except IOError as e:
            # In a full production app, this would log an error
            # and potentially notify the user of a save failure.
            pass

    def add_entry(self, content: str) -> dict | None:
        """
        Adds a new clipboard entry to the history.

        If the content is identical to the most recent entry (case-sensitive),
        it will not be added to avoid redundant entries. Enforces `max_items` limit.

        Args:
            content (str): The text content to be stored.

        Returns:
            dict | None: The added entry dictionary if successful, None if not added
                         (e.g., content is empty or duplicate of the most recent entry).
        """
        content = content.strip()
        if not content:
            return None # Don't add empty content

        # Check if the most recent entry has identical content
        if self._history and self._history[0].get('content') == content:
            return None # Don't add duplicate of the most recent item

        new_entry = {
            "id": uuid.uuid4().hex,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }

        # Add new entry to the beginning (most recent first)
        self._history.insert(0, new_entry)

        # Enforce max_items limit
        if len(self._history) > self.max_items:
            self._history = self._history[:self.max_items]

        self._save_history()
        return new_entry

    def get_history(self, limit: int | None = None, offset: int = 0) -> list[dict]:
        """
        Retrieves a slice of the history, ordered from most recent to oldest.

        Args:
            limit (int | None): The maximum number of entries to return. None for all.
            offset (int): The number of entries to skip from the beginning.
                          Must be non-negative.

        Returns:
            list[dict]: A list of history entries.
        """
        if offset < 0:
            offset = 0

        # Ensure limit is not negative if provided
        if limit is not None and limit < 0:
            limit = 0

        start_index = offset
        # If limit is None, end_index goes to the end of the list.
        # Otherwise, it's offset + limit.
        end_index = offset + limit if limit is not None else len(self._history)

        return self._history[start_index:end_index]

    def get_entry_by_id(self, entry_id: str) -> dict | None:
        """
        Retrieves a specific history entry by its unique ID.

        Args:
            entry_id (str): The unique ID of the entry to retrieve.

        Returns:
            dict | None: The entry dictionary if found, otherwise None.
        """
        for entry in self._history:
            if entry.get("id") == entry_id:
                return entry
        return None

    def delete_entry(self, entry_id: str) -> bool:
        """
        Deletes a specific history entry by its unique ID.

        Args:
            entry_id (str): The unique ID of the entry to delete.

        Returns:
            bool: True if the entry was found and deleted, False otherwise.
        """
        original_len = len(self._history)
        # Rebuild history list, excluding the entry with the given ID
        self._history = [entry for entry in self._history if entry.get("id") != entry_id]

        if len(self._history) < original_len:
            self._save_history()
            return True
        return False

    def clear_history(self):
        """
        Clears all entries from the history.
        """
        self._history = []
        self._save_history()

    def search_history(self, query: str, case_sensitive: bool = False) -> list[dict]:
        """
        Searches history entries for a given query string within their content.

        Args:
            query (str): The string to search for. Cannot be empty.
            case_sensitive (bool): If True, the search is case-sensitive.
                                   Defaults to False (case-insensitive).

        Returns:
            list[dict]: A list of matching history entries, ordered from most recent to oldest.
        """
        if not query:
            return []

        matching_entries = []
        search_query = query if case_sensitive else query.lower()

        for entry in self._history:
            content = entry.get("content", "")
            search_content = content if case_sensitive else content.lower()

            if search_query in search_content:
                matching_entries.append(entry)
        return matching_entries

    def update_max_items(self, new_max_items: int):
        """
        Updates the maximum number of history items to store.
        If the new limit is smaller than the current history size,
        oldest entries are trimmed immediately.

        Args:
            new_max_items (int): The new maximum number of items. Must be a positive integer.

        Raises:
            ValueError: If new_max_items is not a positive integer.
        """
        if not isinstance(new_max_items, int) or new_max_items <= 0:
            raise ValueError("new_max_items must be a positive integer.")

        self.max_items = new_max_items
        if len(self._history) > self.max_items:
            self._history = self._history[:self.max_items]
            self._save_history() # Save changes if history was trimmed