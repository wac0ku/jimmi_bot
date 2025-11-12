"""Module for safely executing tool calls."""

import json
from jimmi_bot.tools import TOOL_REGISTRY


def execute_tool_call(tool_call_json: str) -> str:
    """
    Parses a JSON string representing a tool call, validates it,
    and executes the corresponding tool from the TOOL_REGISTRY.
    This approach avoids using `exec()` and is fundamentally more secure.
    """
    try:
        # 1. Parse the JSON from the LLM
        try:
            tool_call = json.loads(tool_call_json)
        except json.JSONDecodeError:
            return f"Error: Invalid JSON provided by the model: {tool_call_json}"

        # 2. Extract tool name and arguments
        tool_name = tool_call.get("tool_name")
        args = tool_call.get("args", {})

        if not tool_name:
            return "Error: The model did not specify a 'tool_name' in its response."

        # Handle custom error from the generator
        if tool_name == "error":
            return args.get("message", "An unspecified error occurred during generation.")

        # 3. Look up the tool in the registry
        if tool_name not in TOOL_REGISTRY:
            return f"Error: The model requested a tool '{tool_name}' that does not exist."

        tool_function = TOOL_REGISTRY[tool_name]

        # 4. Execute the tool with the provided arguments
        # This is safe because we are calling a specific, known function
        # with a dictionary of arguments, not executing arbitrary code.
        result = tool_function(**args)
        return str(result)

    except Exception as e:
        return f"An unexpected error occurred during tool execution: {e}"

