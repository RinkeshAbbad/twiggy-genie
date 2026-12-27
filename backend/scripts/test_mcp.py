import asyncio
import json
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


BASE_URL = "http://127.0.0.1:5000"


async def main():

    async with httpx.AsyncClient() as client:

        response = await client.post(
            f"{BASE_URL}/api/eval/token",
            json={
                "city": "Pune",
                "diet": "veg",
                "allergens": ["peanut"],
                "budget": 300,
                "address": "Test address, Pune"
            }
        )

        response.raise_for_status()
        token = response.json()["token"]

    print("PASS: Evaluation token generated")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    async with streamablehttp_client(
        f"{BASE_URL}/mcp",
        headers=headers
    ) as (read, write, _):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("PASS: MCP connection initialized")

            tools = await session.list_tools()

            assert len(tools.tools) == 8

            print("PASS: All 8 MCP tools discovered")

            async def call(name, arguments=None):

                result = await session.call_tool(
                    name,
                    arguments=arguments or {}
                )

                if result.isError:
                    raise RuntimeError(
                        f"{name}: {result.content}"
                    )

                if result.structuredContent is not None:
                    return result.structuredContent

                for content in result.content:
                    if content.type == "text":
                        return json.loads(content.text)

                raise RuntimeError(
                    f"No usable result from {name}"
                )

            # Search
            search = await call(
                "search_restaurants",
                {
                    "max_price": 300,
                    "max_eta": 30,
                    "min_spice": 3,
                    "limit": 5
                }
            )

            assert search["count"] > 0

            dish = search["results"][0]

            assert dish["price"] <= 300
            assert dish["eta_minutes"] <= 30
            assert dish["diet"] == "veg"
            assert "peanut" not in dish["allergens"]

            print("PASS: Intelligent food search")
            print("Selected dish:", dish["dish_name"])

            # Menu
            menu = await call(
                "get_menu",
                {
                    "restaurant_id": dish["restaurant_id"]
                }
            )

            assert menu["matching_dishes"] > 0

            print("PASS: Personalized menu retrieved")

            # Add item
            cart = await call(
                "add_to_cart",
                {
                    "dish_id": dish["dish_id"],
                    "quantity": 1
                }
            )

            assert cart["item_count"] == 1

            print("PASS: Item added through MCP")

            # View cart
            cart = await call("view_cart")

            assert cart["item_count"] == 1
            assert cart["guardian_passed"]
            assert cart["total"] <= 300

            print("PASS: Cart verified through MCP")

            # Preview
            preview = await call("preview_order")

            assert preview["status"] == "AWAITING_CONFIRMATION"

            print("PASS: Order preview generated")

            # Simulated customer approval for testing
            order = await call(
                "place_order",
                {
                    "confirmation_id":
                        preview["confirmation_id"]
                }
            )

            assert order["status"] == "PLACED"

            print("PASS: Order placed through MCP")

            order_id = order["order_id"]

            # Track
            tracking = await call(
                "track_order",
                {"order_id": order_id}
            )

            assert tracking["order_id"] == order_id

            print("PASS: Order tracking")

            # Cancel
            cancelled = await call(
                "cancel_order",
                {"order_id": order_id}
            )

            assert cancelled["status"] == "CANCELLED"

            print("PASS: Order cancellation")

            # Verify empty cart
            final_cart = await call("view_cart")

            assert final_cart["item_count"] == 0

            print("PASS: Cart empty after checkout")

    print("\nAll 12 MCP integration checks passed.")


asyncio.run(main())
