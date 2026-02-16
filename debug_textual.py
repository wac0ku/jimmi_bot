import textual
print(f"Textual version: {textual.__version__}")
try:
    from textual import work
    print("Successfully imported work from textual")
except ImportError as e:
    print(f"Failed to import work from textual: {e}")

try:
    from textual.work import work
    print("Successfully imported work from textual.work")
except ImportError as e:
    print(f"Failed to import work from textual.work: {e}")
    
print(dir(textual))
print(dir(textual))
