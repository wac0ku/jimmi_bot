import os
from flask import Flask, send_from_directory, request, Response
import google.generativeai as genai

app = Flask(__name__, static_folder='../../chatbot-gui/gemini-chatbot/out', static_url_path='/')

def configure_gemini():
    """Configures the Gemini API."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("CRITICAL: GEMINI_API_KEY environment variable not set.")
        return False
    try:
        genai.configure(api_key=api_key)
        return True
    except Exception as e:
        print(f"Error configuring Gemini: {e}")
        return False

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve(path):
    return send_from_directory(app.static_folder, path)

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    messages = data.get('messages', [])

    if not configure_gemini():
        return Response("Gemini API not configured.", status=500)

    model = genai.GenerativeModel('gemini-1.5-pro-latest')

    # Simplified prompt for now
    prompt = "\n".join([m['content'] for m in messages if m['role'] == 'user'])

    def generate():
        try:
            response = model.generate_content(prompt, stream=True)
            for chunk in response:
                if chunk.text:
                    # The Vercel AI SDK expects a specific format.
                    # 0:"chunk-text"
                    yield f'0:"{chunk.text}"\n'
        except Exception as e:
            print(f"Error during generation: {e}")
            yield f'0:"Error: {e}"\n'

    return Response(generate(), mimetype='text/plain')

def start_gui():
    """Starts the GUI."""
    app.run(port=5001, debug=False)

if __name__ == "__main__":
    start_gui()