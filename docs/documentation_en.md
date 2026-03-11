# 🚀 Jimmi Bot: Your Productive Office Assistant

**Jimmi Bot** is an intelligent AI assistant designed to automate and simplify your daily office tasks. It uses the **Groq API** (Llama 3.3 70B) for fast natural language processing and a local tool registry for secure execution.

## ✨ Features

- **🤖 Intelligent Task Solving**: Analyzes natural language and selects the right tool from the registry
- **🖥️ Modern TUI**: Beautiful terminal UI with sidebar and chat history (`jimmi_bot fancy`)
- **⬆️ Prompt History**: Arrow up/down to cycle through previous inputs
- **🤖 Agent Mode**: Choose between **Supervised** (confirm each action) and **Autonomous** (agent handles everything)
- **🧠 Thinking Process**: Transparent 4-phase reasoning (Understand → Plan → Execute → Evaluate). JSON is completely hidden!
- **🧩 Prompt Evaluator**: Offline intent categorization and intelligent file discovery.
- **🔄 Multi-Step Tasks**: Decomposes complex prompts ("Do X and then Y") into autonomous subtasks.
- **💻 PC Control**: Execute system commands via natural language
- **📂 File Management**: Find, read, and search files in the secure workspace (`~/.jimmi_bot/workspace`)
- **📊 Data Analysis & Office**: Analyze Excel files, read Word/PDF documents, create charts
- **🗓️ Calendar Integration**: Read `.ics` calendar files for upcoming events
- **🌐 Web Search**: Google searches directly from the command line
- **🔒 Secure & Private**: Sandboxed workspace, command blacklist, encrypted API keys
- **🔧 Easily Extensible**: Add new tools by decorating functions with `@register_tool`

## ⚙️ How it Works

Jimmi Bot uses the **Groq API** (with **Llama 3.3 70B**) to understand your natural language instructions. The LLM analyzes your request, selects the appropriate tool from the registry, and generates a precise JSON plan that is executed locally – no dynamic code execution, only safe function calls.

## 📦 Installation

### Quick Start (Windows)

1. Double-click **`install.bat`** – Sets up the virtual environment and installs all dependencies
2. Set your Groq API Key in the `.env` file
3. Double-click **`start.bat`** – Launches the modern TUI

### Manual Installation

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
pip install -e .
```

*Note: For the voice function on Linux/macOS, you may need `portaudio` (`sudo apt-get install portaudio19-dev` or `brew install portaudio`).*

## 🚀 Usage

```bash
# Modern TUI (Recommended)
jimmi_bot fancy

# Interactive Chat
jimmi_bot interactive

# Single Command
jimmi_bot run "Sum the 'Sales' column in 'sales_data.xlsx'"

# Voice Mode
jimmi_bot voice

# Toggle Agent Mode
jimmi_bot config agent-mode autonomous    # Agent handles everything
jimmi_bot config agent-mode supervised    # You confirm each action

# List Available Tools
jimmi_bot list-tools
```

## 🛠️ Available Tools

| Category | Tools |
|----------|-------|
| Voice Output | `say` |
| File Management | `list_files_in_directory`, `read_text_file`, `search_string_in_file` |
| Office Documents | `sum_excel_column`, `sort_excel_file`, `filter_excel_file`, `read_word_document`, `read_pdf_document`, `create_word_document` |
| Calendar | `get_upcoming_ics_events` |
| Data Analysis | `create_bar_chart` |
| Web Search | `google_search` |
| Communication | `send_email` |
| System & Terminal | `execute_terminal_command`, `get_system_info`, `manage_clipboard`, `list_processes` |

Use `jimmi_bot list-tools` for a complete and up-to-date list.

## 🙌 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for more information.
