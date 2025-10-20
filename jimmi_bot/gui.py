
"""Module for the GUI of the bot using Eel."""

import threading
import eel
import pystray
from PIL import Image, ImageDraw
import os
import google.generativeai as genai
import io
import sys
from dotenv import load_dotenv
from jimmi_bot.executor import execute_code

load_dotenv()

# --- Configuration & Initialization ---

def configure_gemini():
    """Configures the Gemini API."""
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("CRITICAL: GEMINI_API_KEY environment variable not set.")
        # In the GUI, we should show this error message.
        # For now, it prints to the console where the app was started.
        return False
    try:
        genai.configure(api_key=api_key)
        return True
    except Exception as e:
        print(f"Error configuring Gemini: {e}")
        return False

# --- Gemini Interaction ---

def generate_plan_and_code(message):
    """Generates a plan and code from a user message using Gemini."""
    if not configure_gemini():
        return "Error: Gemini API not configured.", ""

    model = genai.GenerativeModel('gemini-1.5-pro-latest')
    
    # This prompt is crucial for the desired output format.
    prompt = f"""You are Jimmi Bot, a helpful assistant. 
    Your goal is to understand the user's request, create a step-by-step plan, and then generate Python code to execute that plan. 
    The user's request is: '{message}'

    You must respond in the following format, using the exact markers:
    [PLAN]
    1. Step one of the plan.
    2. Step two, etc.
    [CODE]
    # Your python code here
    # The code should use the available tools.
    """

    try:
        response = model.generate_content(prompt)
        text = response.text
        
        plan_start = text.find('[PLAN]') + len('[PLAN]')
        code_start = text.find('[CODE]')
        plan = text[plan_start:code_start].strip()

        code_start += len('[CODE]')
        code = text[code_start:].strip()

        return plan, code
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return f"Error: {e}", ""

# --- Eel Exposed Functions ---

@eel.expose
def handle_user_message(message):
    """Handles user messages from the GUI."""
    eel.addBotMessage("Understood. I'm creating a plan...")
    
    plan, code = generate_plan_and_code(message)
    
    eel.updatePlan(plan)
    eel.updateCode(code)

    if code:
        eel.addBotMessage("Plan created. Now executing the code...")
        
        # Capture the output of the executed code
        old_stdout = sys.stdout
        redirected_output = sys.stdout = io.StringIO()
        
        try:
            execute_code(code)
        finally:
            sys.stdout = old_stdout

        result = redirected_output.getvalue()
        if not result:
            result = "Code executed successfully. No output."
        
        eel.addBotMessage(result)
    else:
        eel.addBotMessage("I couldn't generate the code for your request. Please try again.")

# --- GUI Application Class ---

class GuiApp:
    """GUI Application using Eel."""
    def __init__(self):
        self.icon = None

    def create_tray_icon(self):
        """Creates and runs the system tray icon."""
        image = self.create_icon_image()
        menu = pystray.Menu(
            pystray.MenuItem("Quit", self.quit_app),
        )
        self.icon = pystray.Icon("jimmi_bot", image, "Jimmi Bot", menu)
        self.icon.run()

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

    def quit_app(self):
        """Quits the application."""
        if self.icon:
            self.icon.stop()
        # This might not be the cleanest way, but it ensures the app closes.
        os._exit(0)

    def start(self):
        """Starts the Eel GUI and the tray icon."""
        eel.init('jimmi_bot/web')

        tray_thread = threading.Thread(target=self.create_tray_icon)
        tray_thread.daemon = True
        tray_thread.start()

        try:
            eel.start('main.html', size=(600, 800))
        except (SystemExit, MemoryError, KeyboardInterrupt):
            # This will be caught on closing the window. Now we exit gracefully.
            self.quit_app()

def start_gui():
    """Starts the GUI."""
    load_dotenv()
    app = GuiApp()
    app.start()

if __name__ == "__main__":
    start_gui()
