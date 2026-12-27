from google.genai import types


def build_gemini_tools(mcp_tools: list):

    declarations = []

    for tool in mcp_tools:

        declaration = types.FunctionDeclaration(
            name=tool["name"],
            description=tool.get("description") or "",
            parameters_json_schema=tool["inputSchema"]
        )

        declarations.append(declaration)

    return [
        types.Tool(
            function_declarations=declarations
        )
    ]


def extract_function_calls(response):

    calls = []

    for candidate in response.candidates or []:

        if not candidate.content:
            continue

        for part in candidate.content.parts or []:

            if part.function_call:

                call = part.function_call

                calls.append({
                    "name": call.name,
                    "arguments": dict(call.args or {})
                })

    return calls
