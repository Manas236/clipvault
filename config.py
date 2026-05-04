import os
import sys
from pathlib import Path
from typing import Optional

class Config:
    """
    Configuration settings for the ClipVault application.

    This class provides static access to various application settings,
    including paths for data storage, history limits, and display formats.
    It determines platform-specific data directories to ensure proper
    integration with different operating systems.
    """

    APP_NAME: str = "ClipVault"
    DB_FILE_NAME: str = "clipboard_history.json"
    DEFAULT_HISTORY_LIMIT: int = 100
    TIMESTAMP_FORMAT: str = "%Y-%m-%d %H:%M:%S"
    
    # _data_dir is a cache for the application's data directory path.
    # It is initialized on the first call to get_data_dir().
    _data_dir: Optional[Path] = None 

    @classmethod
    def _get_platform_data_dir_base(cls) -> Path:
        """
        Determines the appropriate default base data directory based on the
        operating system's conventions. This is the OS-specific root for
        application data, before appending the application's name.

        - Linux: ~/.local/share/ (following XDG Base Directory Specification)
        - macOS: ~/Library/Application Support/
        - Windows: %APPDATA%/
        """
        home = Path.home()
        # Use sys.platform to identify the operating system without the 'platform' module.
        # sys.platform returns 'win32' for Windows, 'darwin' for macOS, 'linux' for Linux.
        
        if sys.platform.startswith("win"):  # Covers 'win32'
            # On Windows, use the APPDATA environment variable.
            # Fallback to home/AppData/Roaming if APPDATA is somehow not set.
            appdata = os.getenv("APPDATA")
            if appdata:
                return Path(appdata)
            else:
                return home / "AppData" / "Roaming"
        elif sys.platform == "darwin":  # macOS
            return home / "Library" / "Application Support"
        else:  # Linux and other Unix-like systems (following XDG Base Directory Spec, covers 'linux', 'freebsd', etc.)
            # Use XDG_DATA_HOME if set, otherwise default to ~/.local/share.
            xdg_data_home = os.getenv("XDG_DATA_HOME")
            if xdg_data_home:
                return Path(xdg_data_home)
            else:
                return home / ".local" / "share"

    @classmethod
    def get_data_dir(cls) -> Path:
        """
        Returns the absolute path to the application's dedicated data directory.
        This method ensures that the directory exists on the filesystem and
        caches its path for all subsequent calls.
        """
        if cls._data_dir is None:
            # Construct the full path by combining the OS-specific base
            # data directory with the application's name.
            app_data_root = cls._get_platform_data_dir_base()
            cls._data_dir = app_data_root / cls.APP_NAME
            
            # Ensure the directory and its parents exist.
            # `exist_ok=True` prevents an error if the directory already exists.
            cls._data_dir.mkdir(parents=True, exist_ok=True)
            
        return cls._data_dir

    @classmethod
    def get_db_path(cls) -> Path:
        """
        Returns the absolute path to the ClipVault database file.
        This method implicitly ensures that the parent data directory
        for the database file exists by calling `get_data_dir()`.
        """
        return cls.get_data_dir() / cls.DB_FILE_NAME