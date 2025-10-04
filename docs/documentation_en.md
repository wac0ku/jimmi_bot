# 🚀 Jimmi Bot: Your Productive Office Assistant

**Jimmi Bot** is an intelligent, local AI assistant designed to automate and simplify your daily office tasks. It's fast, secure, extensible, and can solve complex problems by dynamically generating Python code.

[![CI](https://github.com/wac0ku/jimmi-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/wac0ku/jimmi-bot/actions/workflows/ci.yml)

## ✨ Features

- **🤖 Intelligent Task Solving**: Addresses complex requests by dynamically generating Python code.
- **🗣️ Voice & Text Control**: Interact via text input, interactive chat, or hands-free using the `voice` command.
- **📂 Comprehensive File Management**: Find, read, and search files on your system.
- **📊 Data Analysis & Office**: Analyze Excel files, read Word documents, and create charts.
- **🗓️ Calendar Integration**: Keep track of your appointments by reading `.ics` calendar files.
- **🌐 Web Search**: Perform Google searches directly from the command line.
- **🔒 Secure & Private**: Runs 100% offline on your system. Requires your explicit consent before any potential file access.
- **🔧 Easily Extensible**: Easily add new tools to expand the bot's capabilities.

## ⚙️ How it Works

Jimmi Bot takes your instruction (e.g., "Summarize the first 10 lines of 'report.txt'") and converts it into executable Python code using a local large language model (LLM). This code utilizes a library of predefined **tools** (`tools.py`) to access files, perform calculations, or execute other actions. Before the generated code is executed, it is displayed to you for review and requires your consent.

## 📦 Installation

Installation takes less than 5 minutes.

1.  **Set up Ollama:**
    - Install [Ollama](https://ollama.com/) for your operating system.
    - Download the required AI models:
      ```bash
      ollama pull phi3:mini
      ollama pull gemma2:2b # Optional, alternative model
      ```

2.  **Install Dependencies:**
    *Note: For the voice function on Linux/macOS, you might need to install `portaudio` (`sudo apt-get install portaudio19-dev` or `brew install portaudio`) and `PyAudio` (`pip install PyAudio`).*
    ```bash
    pip install -r requirements.txt
    ```

3.  **Install Bot:**
    Install the package in "editable" mode so that code changes take effect immediately:
    ```bash
    pip install -e .
    ```

## 🚀 Usage

Jimmi Bot offers various modes for interaction.

### Interactive Chat
Start a continuous dialogue with the bot.
```bash
jimmi_bot interactive
```

### Single Command
Execute a single, specific task.
```bash
jimmi_bot run "Sum the 'Sales' column in 'sales_data.xlsx'"
jimmi_bot run "Read the appointments for the next 3 days from my calendar 'private.ics'"
```

### Voice Chat
Control the bot with your voice.
```bash
jimmi_bot voice
```

### List Tools
Display all available tools that the bot can use.
```bash
jimmi_bot list-tools
```

### Configuration
Change the configuration, e.g., the language model used.
```bash
jimmi_bot config model gemma2:2b
```

## 🛠️ Available Tools

Jimmi Bot has a set of tools categorized as follows:

- **Voice Output**: `say`
- **File Management**: `list_files_in_directory`, `read_text_file`, `search_string_in_file`
- **Office Documents**: `sum_excel_column`, `sort_excel_file`, `read_word_document`
- **Calendar & Appointments**: `get_upcoming_ics_events`
- **Data Analysis**: `create_bar_chart`
- **Web Search**: `google_search`

Use `jimmi_bot list-tools` for a complete and up-to-date list.

## 🙌 Contributing

Contributions are welcome! If you have ideas for new features or have found a bug, please read the [CONTRIBUTING.md](CONTRIBUTING.md) for more information.
