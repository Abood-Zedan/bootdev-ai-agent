import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from call_function import call_function
from tools import available_functions


def main():
    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("GEMINI_API_KEY not found")

    parser = argparse.ArgumentParser()
    parser.add_argument("user_prompt", type=str)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    client = genai.Client(api_key=api_key)

    messages = [
        types.Content(
            role="user",
            parts=[types.Part(text=args.user_prompt)]
        )
    ]

    function_results = []

    for _ in range(20):

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                tools=[available_functions],
                temperature=0,
            ),
        )

        if response.usage_metadata is None:
            raise RuntimeError("Missing usage metadata")

        # append model candidates to memory
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        # verbose token info
        if args.verbose:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        # function calls handling
        if response.function_calls:
            function_results = []

            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)

                if not function_call_result.parts:
                    raise RuntimeError("Empty function result")

                tool_response = function_call_result.parts[0].function_response.response
                if tool_response is None:
                    raise RuntimeError("Tool returned empty response")

                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {tool_response}")

            # send tool results back to model
            messages.append(
                types.Content(role="user", parts=function_results)
            )

        else:
            # final answer
            print("Final response:")
            print(response.text)
            return

    print("Agent stopped: too many iterations without final response")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
