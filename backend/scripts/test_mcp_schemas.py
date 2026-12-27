import asyncio
import httpx

from app.agent.mcp_client import connect_mcp


async def main():

    async with httpx.AsyncClient() as http:

        response = await http.post(
            "http://127.0.0.1:5000/api/eval/token",
            json={
                "city": "Pune",
                "diet": "veg",
                "allergens": ["peanut"],
                "budget": 500
            }
        )

        response.raise_for_status()
        token = response.json()["token"]

    async with connect_mcp(token) as client:

        tools = await client.list_tools()

        assert len(tools) == 8

        for tool in tools:

            name = tool["name"]

            assert tool.get("inputSchema"), (
                f"{name}: Missing input schema"
            )

            output = tool.get("outputSchema")

            assert output, (
                f"{name}: Missing output schema"
            )

            assert output.get("properties"), (
                f"{name}: Generic output schema"
            )

            print(
                f"PASS: {name} — "
                "typed input and output schemas"
            )

        print("\nALL 8 MCP CONTRACT TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
