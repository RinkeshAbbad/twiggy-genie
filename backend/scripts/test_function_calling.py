import asyncio
import httpx

from google.genai import types

from app.agent.client import generate_response
from app.agent.mcp_client import connect_mcp
from app.agent.tool_registry import (
    build_gemini_tools,
    extract_function_calls
)
from app.agent.prompts import SYSTEM_PROMPT


async def main():

    async with httpx.AsyncClient() as client:

        response = await client.post(
            "http://127.0.0.1:5000/api/eval/token",
            json={
                "city": "Pune",
                "diet": "veg",
                "allergens": ["peanut"],
                "budget": 300
            }
        )

        response.raise_for_status()
        token = response.json()["token"]

    async with connect_mcp(token) as mcp:

        mcp_tools = await mcp.list_tools()

        gemini_tools = build_gemini_tools(
            mcp_tools
        )

        assert len(
            gemini_tools[0].function_declarations
        ) == 8

        print("PASS: MCP schemas converted")

        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=gemini_tools,
            temperature=0,
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=True
                )
            )
        )

        result = await asyncio.to_thread(
            generate_response,
            contents=(
                "Find me spicy vegetarian food "
                "under Rs.300 that arrives "
                "within 30 minutes. No peanuts."
            ),
            config=config
        )

        calls = extract_function_calls(
            result["response"]
        )

        assert calls, "Gemini selected no tools"

        print("PASS: Gemini function calling")

        for call in calls:

            print("\nSelected tool:", call["name"])
            print("Arguments:", call["arguments"])

        search_call = next(
            (
                call for call in calls
                if call["name"] == "search_restaurants"
            ),
            None
        )

        assert search_call is not None

        print("PASS: Correct tool selected")

        arguments = search_call["arguments"]

        assert arguments.get("max_price") == 300
        assert arguments.get("max_eta") == 30
        assert arguments.get("min_spice", 0) >= 3
        assert not arguments.get("cuisine")
        assert not arguments.get("query")

        print("PASS: Customer constraints extracted")

        tool_result = await mcp.call_tool(
            "search_restaurants",
            arguments
        )

        assert tool_result["success"]

        print("PASS: AI-selected tool executed")
        print(
            "Matching dishes:",
            tool_result["data"]["count"]
        )

        print("\nModel:", result["model"])
        print("AI latency:", result["latency_ms"], "ms")
        print("MCP latency:", tool_result["latency_ms"], "ms")

    print("\nAll 5 function-calling checks passed.")


asyncio.run(main())
