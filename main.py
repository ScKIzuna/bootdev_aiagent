import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import call_function, available_functions
from prompts import system_prompt, temperature

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("GEMINI_API_KEY environment variable not set")

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User_prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]


def main():
    print("Hello from aiagent!")
    client = genai.Client(api_key=api_key)
    for iteration in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
                temperature=temperature,
            ),
        )
        if response.candidates:
            for cand in response.candidates:
                messages.append(cand.content)

        if args.verbose is True:
            if response.usage_metadata is None:
                raise RuntimeError("Failed API request")
            else:
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
                print(f"User prompt: {args.user_prompt}")
                with open("response_log.txt", "a+") as f:
                    f.write(f"\n\n{args.user_prompt}\n\n{response.text}")
        if response.function_calls:
            function_call_result = []
            for function_call in response.function_calls:
                print(f"- Calling function: {function_call.name}({function_call.args})")
                with open("function_calls_log.txt", "a+") as f:
                    f.write(
                        f"\n\n{args.user_prompt}\nCalling function: {function_call.name}({function_call.args})"
                    )
                function_call_result.append(call_function(function_call))
        else:
            return response.text
        function_responses = []
        for call_result in function_call_result:
            if call_result.parts is None:
                return ("Error: Function call returned no result")
            if call_result.parts[0].function_response is None:
                return ("Error: Function call result is not a function response")
            if call_result.parts[0].function_response.response is None:
                return ("Error: Function call result is None")
            if args.verbose:
                print(f"-> {call_result.parts[0].function_response.response}")
            function_responses.append(call_result.parts[0])
        messages.append(types.Content(role="user", parts=function_responses))
    print("Error: Max iterations reached")
    sys.exit(1)


if __name__ == "__main__":
    main()
