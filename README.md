# ClipVault

ClipVault is a command-line utility designed to augment the standard system clipboard by maintaining a persistent history of copied text. Whenever a user issues a command to save the current clipboard content, ClipVault captures the text along with a timestamp and stores it securely in a local flat-file database (JSON). This allows users to easily review, search, and retrieve previously copied items, preventing the common frustration of overwriting valuable information. Beyond simply listing entries, users can quickly re-copy any historical item back to their active clipboard, streamlining workflows for developers, writers, and anyone who frequently copies and pastes text. Features include managing history size limits, clearing old entries, and displaying detailed information about each item, making it a practical and efficient tool to boost everyday productivity without complex setup.

## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Modules](#modules)
- [Future Work](#future-work)
- [License](#license)

## Installation

```bash
git clone <repo-url>
cd clipvault
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Run the main entry point to start ClipVault.

## Project Structure

```
├── cli.py
├── config.py
├── clipboard_interface.py
├── history_storage.py
├── history_manager.py
├── search_filter.py
├── data_exporter.py
├── clipboard_monitor.py
├── interactive_selector.py
├── requirements.txt
└── README.md
```

## Modules

- **cli**: Core module for cli functionality.
- **config**: Core module for config functionality.
- **utils**: Core module for utils functionality.
- **storage**: Core module for storage functionality.
- **core**: Core module for core functionality.

## Future Work

- [ ] Add comprehensive test suite
- [ ] Implement CI/CD pipeline
- [ ] Add Docker support
- [ ] Improve error handling and edge cases
- [ ] Add configuration documentation
- [ ] Performance optimization

## License

This project is licensed under the MIT License.
