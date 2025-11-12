from flask import Flask, request, jsonify
from flask_cors import CORS
from jimmi_bot.generator import CodeGenerator
from jimmi_bot.executor import execute_tool_call

app = Flask(__name__)
# Restrict CORS to the frontend's development server address
CORS(app, resources={r"/chat": {"origins": "http://localhost:3000"}})

generator = CodeGenerator()

@app.route('/chat', methods=['POST'])
def chat():
    """
    Handles chat requests.
    Expects a JSON body with 'prompt' and 'history'.
    """
    data = request.get_json()
    prompt = data.get('prompt')
    history = data.get('history', [])

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

    # Generate a tool call JSON
    tool_call_json = generator.generate(prompt, history=history)

    # Execute the tool call and capture the output
    execution_result = execute_tool_call(tool_call_json)

    # The model's response in the history should be the tool's output
    history.append({"role": "user", "content": prompt})
    history.append({"role": "model", "content": execution_result})

    return jsonify({"response": execution_result})

if __name__ == '__main__':
    app.run(port=5001, debug=True)
