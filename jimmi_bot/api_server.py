from flask import Flask, request, jsonify
from flask_cors import CORS
from jimmi_bot.generator import CodeGenerator
from jimmi_bot.executor import execute_code

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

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

    # Generate code
    generated_code = generator.generate(prompt, history=history)

    # Execute code and capture output
    execution_result = execute_code(generated_code)

    return jsonify({"response": execution_result})

if __name__ == '__main__':
    app.run(port=5001, debug=True)
