import asyncio
import httpx

from app.agent.mcp_client import connect_mcp, MCPToolError

BASE = "http://127.0.0.1:5000"


async def main():

    async with httpx.AsyncClient() as http:
        response = await http.post(
            f"{BASE}/api/eval/token",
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

        async def call(name, args=None):
            result = await client.call_tool(name, args or {})
            return result["data"]

        search = await call(
            "search_restaurants",
            {"max_price": 250, "limit": 5}
        )

        assert search["results"], "No matching dishes"

        dish_id = search["results"][0]["dish_id"]

        await call("add_to_cart", {
            "dish_id": dish_id,
            "quantity": 1
        })

        preview = await call("preview_order")
        old_id = preview["confirmation_id"]

        print("PASS 1: Initial confirmation generated")

        await call("add_to_cart", {
            "dish_id": dish_id,
            "quantity": 2,
            "operation": "set"
        })

        await call("add_to_cart", {
            "dish_id": dish_id,
            "quantity": 1,
            "operation": "set"
        })

        try:
            await call("place_order", {
                "confirmation_id": old_id
            })
        except MCPToolError:
            print("PASS 2: Restored cart cannot reuse old confirmation")
        else:
            raise AssertionError("Stale confirmation accepted")

        first = await call("preview_order")
        second = await call("preview_order")

        try:
            await call("place_order", {
                "confirmation_id": first["confirmation_id"]
            })
        except MCPToolError:
            print("PASS 3: New preview invalidates previous preview")
        else:
            raise AssertionError("Older preview accepted")

        order = await call("place_order", {
            "confirmation_id": second["confirmation_id"]
        })

        assert order["status"] == "PLACED"

        print("PASS 4: Latest valid confirmation works")
        print("\nALL 4 STALE CONFIRMATION TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
