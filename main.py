import sys
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

from prompts import system_prompt
from call_function import available_functions

def main():
    load_dotenv()
    
    if '--verbose' in sys.argv:
        verbose_mode = True
    else:
        verbose_mode = False    

    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)

    if verbose_mode:
        print(f"User prompt: {user_prompt}\n")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    generate_content(client, messages, verbose_mode)

def generate_content(client, messages, verbose_mode):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        )
    )

    if verbose_mode:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)
    print("Response:")
    print(response.text)

    if not response.function_calls:
        return response.text
    
    for function_call_part in response.function_calls:
        #print(f"Calling function: {function_call_part.name}({function_call_part.args})")
        call_function(function_call_part, verbose_mode)

def call_function(function_call_part, verbose=False):
    """
    Handles a function call requested by the LLM using google.genai.types.
    Automatically injects working_directory='./calculator'
    and returns a google.genai.types.Content response.
    """

    function_name = function_call_part.name
    function_args = dict(function_call_part.args or {})

    # Logging
    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    # ---- 1. Unknown function → return error Content ----
    if function_name not in available_functions.function_declarations:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    # Inject required working_directory
    function_args["working_directory"] = "./calculator"

    # Call function
    try:
        function_result = function_name(**function_args)

    except Exception as e:
        # Return exception as error payload
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": str(e)},
                )
            ],
        )

    # ---- 2. Success → return result Content ----
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )

if __name__ == "__main__":
    main()
