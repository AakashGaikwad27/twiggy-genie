from google.genai import types

from app.agent.gemini_client import (
    get_gemini_client,
    GEMINI_MODEL
)

from app.agent.prompts import GENIE_SYSTEM_PROMPT


def main():

    print("=" * 60)
    print("GENIE FUNCTION CALLING TEST")
    print("=" * 60)

    client = get_gemini_client()

    search_tool = types.FunctionDeclaration(
        name="search_restaurants",
        description=(
            "Search suitable restaurants based on "
            "food preferences, budget and cuisine."
        ),
        parameters_json_schema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string"
                },
                "max_price": {
                    "type": "integer"
                },
                "limit": {
                    "type": "integer"
                }
            }
        }
    )

    config = types.GenerateContentConfig(
        system_instruction=GENIE_SYSTEM_PROMPT,
        temperature=0,
        tools=[
            types.Tool(
                function_declarations=[
                    search_tool
                ]
            )
        ],
        automatic_function_calling=(
            types.AutomaticFunctionCallingConfig(
                disable=True
            )
        )
    )

    user_message = (
        "Find me Jain food under 300 rupees."
    )

    print("\nUser:", user_message)

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=user_message,
        config=config
    )

    function_calls = response.function_calls

    assert function_calls, (
        "Gemini did not generate a function call."
    )

    for call in function_calls:

        print("\nSelected tool:", call.name)
        print("Arguments:", call.args)

        assert call.name == "search_restaurants"

        assert call.args.get("max_price") == 300

    print("\n[PASS] Gemini selected the correct tool")
    print("[PASS] Budget extracted correctly")

    print("\n" + "=" * 60)
    print("FUNCTION CALLING TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":

    main()