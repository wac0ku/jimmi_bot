"Module for API integration with Gemini."

import getpass
import os
import time
from collections import deque
import tkinter as tk
from tkinter import messagebox

import google.generativeai as genai
from rich.console import Console
from rich.markdown import Markdown

console = Console()

# Gemini API Free Tier Limits
# - Rate: 60 requests per minute
# - Daily: 1,000 requests per day
# The daily limit is not handled here and should be monitored by the user.
REQUESTS_PER_MINUTE = 60
SECONDS_PER_MINUTE = 60
REQUEST_TIMESTAMPS = deque()




def get_gemini_api_key():
    """
    Retrieves the Gemini API key from environment variables.
    If not found, prompts the user to enter it securely.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        # This is a simple console prompt. In the GUI, we'll need a graphical prompt.
        print("GEMINI_API_KEY not found in environment variables.")
        api_key = getpass.getpass("Please enter your Gemini API key: ")
        # For future sessions, it's better to set it as an environment variable.
        # This script won't permanently store the key.
    return api_key


def configure_gemini():
    """
    Configures the Gemini API with the provided key.
    """
    try:
        api_key = get_gemini_api_key()
        if not api_key:
            console.print("[bold red]API Key is missing. Cannot proceed.[/bold red]")
            return False
        genai.configure(api_key=api_key)
        return True
    except Exception as e:
        console.print(f"[bold red]Failed to configure Gemini API: {e}[/bold red]")
        return False


def get_user_consent(parent_window):
    """
    Asks for user consent to upload data to the Gemini API using a Tkinter dialog.
    """
    return messagebox.askyesno(
        "Data Upload Confirmation",
        "Allow data to be sent to the Google Gemini API for processing?\n\n"  # Corrected newline escape
        "Your data will be used only for this request and will not be stored in the cloud.",
        parent=parent_window,
    )


def process_document_with_gemini(
    file_path: str, task_prompt: str, parent_window: tk.Tk
):
    """
    Processes a document using the Gemini API after getting user consent.

    Args:
        file_path (str): The absolute path to the document.
        task_prompt (str): The user's instruction for what to do with the document.
        parent_window (tk.Tk): The parent Tkinter window for dialogs.

    Returns:
        str: The processed content from the Gemini API or an error message.
    """
    if not os.path.exists(file_path):
        return "[bold red]Error: File not found.[/bold red]"

    # 1. Check for consent
    if not get_user_consent(parent_window):
        return "[bold yellow]Processing cancelled. User did not give consent for data upload.[/bold yellow]"

    # 2. Configure API (it's quick and handles key checking)
    if not configure_gemini():
        return "[bold red]Error: Gemini API not configured. Please check your API key.[/bold red]"

    console.print(
        f"\n[bold blue]Processing '{os.path.basename(file_path)}' with Gemini...[/bold blue]"
    )

    try:
        # 3. Upload the file to the Gemini API
        console.print("Uploading file...")
        uploaded_file = genai.upload_file(path=file_path)
        console.print(f"File '{uploaded_file.display_name}' uploaded successfully.")

        # 4. Create the model prompt (securely)
        model = genai.GenerativeModel(model_name="models/gemini-2.5-pro")
        # Mitigate prompt injection by separating instructions from user input
        prompt_parts = [
            "You are an assistant analyzing a document.",
            "The user's instruction is:",
            task_prompt,
            "Please analyze the attached document based on this instruction.",
            uploaded_file
        ]

        # Rate Limiting: Ensure we do not exceed 60 requests per minute.
        current_time = time.monotonic()
        # Remove timestamps older than a minute
        while REQUEST_TIMESTAMPS and REQUEST_TIMESTAMPS[0] <= current_time - SECONDS_PER_MINUTE:
            REQUEST_TIMESTAMPS.popleft()

        if len(REQUEST_TIMESTAMPS) >= REQUESTS_PER_MINUTE:
            # Calculate how long to wait
            time_to_wait = REQUEST_TIMESTAMPS[0] - (current_time - SECONDS_PER_MINUTE)
            console.print(f"[bold yellow]Rate limit nearly reached. Waiting for {time_to_wait:.2f} seconds...[/bold yellow]")
            if time_to_wait > 0:
                time.sleep(time_to_wait)
        
        REQUEST_TIMESTAMPS.append(time.monotonic())
        
        # 5. Make the API call
        console.print("Generating content...")
        response = model.generate_content(prompt_parts)

        # 6. Clean up the file from the API service
        console.print(
            f"Deleting file '{uploaded_file.display_name}' from the service..."
        )
        genai.delete_file(uploaded_file.name)
        console.print("File deleted successfully.")

        return response.text

    except Exception as e:
        console.print(
            f"[bold red]An error occurred during Gemini API call: {e}[/bold red]"
        )
        return f"[bold red]Error: Failed to process the document with Gemini API. Details: {e}[/bold red]"



if __name__ == "__main__":
    # Example usage for testing this module directly
    # This part will not run when imported elsewhere.

    # Create a dummy Tkinter root window for the message box
    root = tk.Tk()
    root.withdraw()  # Hide the root window

    # --- Test Case ---
    # Create a dummy file to test
    test_file = "test_document.txt"
    with open(test_file, "w") as f:
        f.write("This is a test document for the Gemini API integration.")

    file_path = os.path.abspath(test_file)
    prompt = "Summarize this document in one sentence."

    # Set your API key as an environment variable for this to work
    # For example: export GEMINI_API_KEY='your_key_here'
    if os.environ.get("GEMINI_API_KEY"):
        result = process_document_with_gemini(file_path, prompt, root)
        console.print("\n[bold green]Result:[/bold green]")
        console.print(Markdown(result))
    else:
        console.print(
            "[bold yellow]Skipping test: GEMINI_API_KEY environment variable not set.[/bold yellow]"
        )

    # Clean up the dummy file
    os.remove(test_file)

    # Destroy the dummy window
    root.destroy()
