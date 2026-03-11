
from duckduckgo_search import DDGS
import logging

# Configure logging
logging.basicConfig(level=logging.DEBUG)

print("Starting direct DDGS search...")
try:
    results = list(DDGS().text("Python test", max_results=5, backend='html'))
    print(f"Results found: {len(results)}")
    for r in results:
        print(r)
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
