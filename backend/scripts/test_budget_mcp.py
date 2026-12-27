import asyncio
import httpx
from decimal import Decimal

from app.agent.mcp_client import connect_mcp, MCPToolError

BASE = "http://127.0.0.1:5000"


async def main():

    async with httpx.AsyncClient() as http:
        r = await http.post(
            f"{BASE}/api/eval/token",
            json={
                "city": "Pune",
                "diet": "veg",
                "allergens": ["peanut"],
                "budget": 300
            }
        )

        r.raise_for_status()
        token = r.json()["token"]

    async with connect_mcp(token) as client:

        async def call(name, args=None):
            result = await client.call_tool(name, args or {})
            return result["data"]

        async def expect_rejection(name, args):
            try:
                await call(name, args)
            except MCPToolError:
                return

            raise AssertionError("Budget violation accepted")

        search = await call(
            "search_restaurants",
            {"max_price": 300, "limit": 50}
        )

        dish = next(
            d for d in search["results"]
            if 150 < d["price"] <= 300
        )

        dish_id = dish["dish_id"]

        print("Selected dish:", dish["dish_name"])
        print("Price:", dish["price"])

        cart = await call("add_to_cart", {
            "dish_id": dish_id,
            "quantity": 1,
            "max_budget": 300
        })

        assert cart["cart_budget_limit"] == 300
        assert cart["within_order_budget"]

        print("PASS 1: Explicit budget persisted")

        await expect_rejection("add_to_cart", {
            "dish_id": dish_id,
            "quantity": 1
        })

        print("PASS 2: Cumulative budget violation rejected")

        cart = await call("view_cart")

        assert cart["item_count"] == 1
        assert Decimal(str(cart["total"])) == Decimal(str(dish["price"]))

        print("PASS 3: Failed operation rolled back")

        await expect_rejection("add_to_cart", {
            "dish_id": dish_id,
            "quantity": 1,
            "max_budget": 1000
        })

        print("PASS 4: Silent budget increase rejected")

        await expect_rejection("preview_order", {
            "max_budget": 100
        })

        print("PASS 5: Over-budget checkout rejected")

        preview = await call("preview_order")

        assert preview["cart"]["total"] <= 300

        order = await call("place_order", {
            "confirmation_id": preview["confirmation_id"]
        })

        assert order["status"] == "PLACED"
        assert order["total"] <= 300

        print("PASS 6: Valid order placed within budget")

        cart = await call("view_cart")

        assert not cart["items"]
        assert cart["cart_budget_limit"] is None

        print("PASS 7: Budget reset after checkout")

        print("\nALL 7 MCP BUDGET TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
