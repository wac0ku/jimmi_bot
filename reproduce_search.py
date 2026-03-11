
from jimmi_bot.tools.web import google_search
import logging

# Configure logging to see info/warnings
logging.basicConfig(level=logging.DEBUG)

print("Starting search...")
result = google_search("Python programming", num_results=3)
print(f"Result:\n{result}")
