import asyncio
import httpx

from app.agent.mcp_client import connect_mcp, MCPToolError


async def main():

    async with httpx.AsyncClient() as http:
        r = await http.post(
            "http://127.0.0.1:5000/api/eval/token",
            json={
                "city": "Pune",
                "diet": "veg",
                "allergens": ["peanut"],
                "budget": 5000
            }
        )

        r.raise_for_status()
        token = r.json()["token"]

    async with connect_mcp(token) as client:

        async def call(name, args=None):
            result = await client.call_tool(name, args or {})
            return result["data"]

        search = await call(
            "search_restaurants",
            {"limit": 50}
        )

        dish = next(
            d for d in search["results"]
            if 100 <= d["price"] <= 500
        )

        quantity = int(2000 // dish["price"]) + 1

        cart = await call("add_to_cart", {
            "dish_id": dish["dish_id"],
            "quantity": quantity,
            "max_budget": 5000
        })

        assert cart["total"] > 2000
        assert cart["high_value_order"]

        print("PASS 1: High-value cart created")
        print("Cart total:", cart["total"])

        preview = await call("preview_order")

        assert preview["double_confirmation_required"]

        print("PASS 2: Double confirmation required")

        first = await call("place_order", {
            "confirmation_id": preview["confirmation_id"]
        })

        assert first["status"] == "SECOND_CONFIRMATION_REQUIRED"
        assert first.get("order_id") is None

        print("PASS 3: First approval does not place order")

        cart = await call("view_cart")
        assert cart["items"]

        print("PASS 4: Cart retained after first approval")

        try:
            await call("place_order", {
                "confirmation_id": preview["confirmation_id"]
            })
        except MCPToolError:
            print("PASS 5: First confirmation cannot be reused")
        else:
            raise AssertionError("Confirmation replay accepted")

        second = await call("place_order", {
            "confirmation_id": first["confirmation_id"]
        })

        assert second["status"] == "PLACED"
        assert second["order_id"]

        print("PASS 6: Second approval places order")

        cart = await call("view_cart")
        assert not cart["items"]
        assert cart["cart_budget_limit"] is None

        print("PASS 7: Cart cleared and budget reset")

        print("\nALL 7 HIGH-VALUE MCP TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
