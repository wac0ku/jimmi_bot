# Jimmi Bot

A local, GDPR-compliant CLI chatbot for solving office tasks.

[![Python CI](https://github.com/your-username/jimmi_bot/actions/workflows/ci.yml/badge.svg)](https://github.com/your-username/jimmi_bot/actions/workflows/ci.yml)

## Features

- **Interactive Chat**: A REPL for conversational task execution.
- **Direct Command Execution**: Run tasks with a single command.
- **Office Automation**: Built-in tools for Excel, Word, and PDF.
- **GDPR Compliant**: Runs 100% locally, no data sharing, explicit consent for file access.
- **Extensible**: Add new commands and tools via plugins.
- **Offline LLM**: Uses a locally running Ollama model (`phi3:mini`) for generation.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/jimmi_bot.git
    cd jimmi_bot
    ```

2.  **Install Ollama:**
    Follow the instructions at [https://ollama.ai/](https://ollama.ai/). Then pull the model:
    ```bash
    ollama pull phi3:mini
    ```

3.  **Create a virtual environment and install dependencies:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`
    pip install -r requirements.txt
    ```

4.  **Install the CLI tool in editable mode:**
    ```bash
    pip install -e .
    ```

## Usage

### Interactive Mode

Start the chat interface:

```bash
jimmi chat
```

> You: Sum up column B in the file `report.xlsx`.

### Non-Interactive Mode

Run a task directly:

```bash
jimmi run "Create a summary of the document `meeting_notes.docx`."
```

## Configuration

The configuration is stored in `config.json`. The `consent_mode` can be set to `on` (default, requires consent for every file operation) or `off`.
