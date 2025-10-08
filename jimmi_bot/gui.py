
import tkinter as tk
from tkinter import scrolledtext, filedialog
from PIL import Image, ImageDraw
import pystray
from rich.console import Console
from rich.text import Text
import threading
import os

# Local imports
from jimmi_bot.api_integration import process_document_with_gemini

# Create a console for rich text formatting in the GUI
console = Console()

class ClippyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Jimmi Bot")
        self.root.geometry("400x300")
        self.root.attributes("-topmost", True) # Always on top
        self.root.protocol("WM_DELETE_WINDOW", self.hide_window)

        self.create_widgets()
        self.create_tray_icon()

    def create_widgets(self):
        # Main frame
        main_frame = tk.Frame(self.root)
        main_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # File Path
        file_frame = tk.Frame(main_frame)
        file_frame.pack(fill=tk.X)
        tk.Label(file_frame, text="File Path:").pack(side=tk.LEFT)
        self.file_path_entry = tk.Entry(file_frame)
        self.file_path_entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(5, 0))
        self.browse_button = tk.Button(file_frame, text="...", command=self.browse_file)
        self.browse_button.pack(side=tk.RIGHT)

        # Task Prompt
        tk.Label(main_frame, text="Task:").pack(anchor=tk.W, pady=(5, 0))
        self.task_entry = tk.Entry(main_frame)
        self.task_entry.pack(fill=tk.X)
        self.task_entry.insert(0, "Summarize the document.")

        # Submit Button
        self.submit_button = tk.Button(main_frame, text="Run Task", command=self.run_task)
        self.submit_button.pack(pady=5)

        # Output Area
        tk.Label(main_frame, text="Result:").pack(anchor=tk.W, pady=(5, 0))
        self.output_text = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, state=tk.DISABLED, height=10)
        self.output_text.pack(fill=tk.BOTH, expand=True)

    def browse_file(self):
        file_path = filedialog.askopenfilename(
            title="Select a file",
            filetypes=([
                ("Office Documents", "*.pdf *.xlsx *.docx *.pptx"),
                ("All files", "*.*"),
            ])
        )
        if file_path:
            self.file_path_entry.delete(0, tk.END)
            self.file_path_entry.insert(0, file_path)

    def run_task(self):
        file_path = self.file_path_entry.get()
        task = self.task_entry.get()

        if not file_path or not task:
            self.display_result("Error: File path and task are required.", "red")
            return

        self.display_result("Processing... Please wait.", "blue")
        self.submit_button.config(state=tk.DISABLED)

        # Run API call in a separate thread to keep the GUI responsive
        threading.Thread(
            target=self.process_in_background,
            args=(file_path, task)
        ).start()

    def process_in_background(self, file_path, task):
        result = process_document_with_gemini(file_path, task, self.root)
        
        # Schedule the result display back on the main GUI thread
        self.root.after(0, self.display_result, result)
        self.root.after(0, lambda: self.submit_button.config(state=tk.NORMAL))

    def display_result(self, text, color="black"):
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        
        # Use Rich to handle Markdown-like formatting and convert to Tkinter tags
        rich_text = Text.from_markup(text)
        self.output_text.insert(tk.END, str(rich_text))
        self.output_text.config(state=tk.DISABLED)

    def create_tray_icon(self):
        """Creates and runs the system tray icon in a separate thread."""
        image = self.create_icon_image()
        menu = pystray.Menu(
            pystray.MenuItem("Show", self.show_window, default=True),
            pystray.MenuItem("Quit", self.quit_app)
        )
        self.icon = pystray.Icon("jimmi_bot", image, "Jimmi Bot", menu)
        
        # Run the icon in a non-blocking way
        threading.Thread(target=self.icon.run, daemon=True).start()

    def create_icon_image(self):
        """Creates a simple placeholder image for the tray icon."""
        width = 64
        height = 64
        color1 = "black"
        color2 = "white"
        image = Image.new("RGB", (width, height), color2)
        dc = ImageDraw.Draw(image)
        dc.rectangle((width // 2, 0, width, height // 2), fill=color1)
        dc.rectangle((0, height // 2, width // 2, height), fill=color1)
        return image

    def show_window(self):
        self.root.deiconify() # Un-hides the window
        self.root.lift()
        self.root.focus_force()

    def hide_window(self):
        self.root.withdraw() # Hides the window

    def quit_app(self):
        self.icon.stop()
        self.root.quit()

def start_gui():
    root = tk.Tk()
    app = ClippyApp(root)
    root.mainloop()

if __name__ == "__main__":
    start_gui()
