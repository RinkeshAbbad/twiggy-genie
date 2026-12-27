import asyncio
import httpx

from app.agent.mcp_client import connect_mcp

BASE_URL = "http://127.0.0.1:5000"


async def main():

    async with httpx.AsyncClient(
        base_url=BASE_URL,
        timeout=30
    ) as http:

        profile = {
            "city": "Pune",
            "diet": "veg",
            "allergens": ["peanut"],
            "budget": 1000
        }

        async def create_user():
            r = await http.post(
                "/api/eval/token",
                json=profile
            )
            r.raise_for_status()
            return r.json()["token"]

        token = await create_user()
        other_token = await create_user()

        headers = {
            "Authorization": f"Bearer {token}"
        }

        other_headers = {
            "Authorization": f"Bearer {other_token}"
        }

        async def rest(method, path, **kwargs):
            r = await http.request(
                method,
                "/api/commerce" + path,
                headers=headers,
                **kwargs
            )
            r.raise_for_status()
            return r.json()

        r = await http.get("/api/commerce/cart")
        assert r.status_code == 401

        print("PASS 1: Unauthenticated access rejected")

        async with connect_mcp(token) as client:

            async def mcp(name, args=None):
                result = await client.call_tool(
                    name, args or {}
                )
                return result["data"]

            search = await mcp(
                "search_restaurants",
                {"max_price": 400, "limit": 20}
            )

            dish = search["results"][0]

            print("Selected dish:", dish["dish_name"])

            cart = await rest(
                "POST", "/cart",
                json={
                    "dish_id": dish["dish_id"],
                    "quantity": 1,
                    "max_budget": 1000
                }
            )

            assert cart["item_count"] == 1

            print("PASS 2: REST cart mutation")

            mcp_cart = await mcp("view_cart")

            assert mcp_cart["total"] == cart["total"]
            assert mcp_cart["items"] == cart["items"]

            print("PASS 3: REST cart visible through MCP")

            await mcp("add_to_cart", {
                "dish_id": dish["dish_id"],
                "quantity": 2,
                "operation": "set"
            })

            cart = await rest("GET", "/cart")

            assert cart["item_count"] == 2

            print("PASS 4: MCP mutation visible through REST")

            r = await http.get(
                "/api/commerce/cart",
                headers=other_headers
            )

            r.raise_for_status()
            assert not r.json()["items"]

            print("PASS 5: Per-user cart isolation")

            preview = await mcp("preview_order")

            assert preview["status"] == "AWAITING_CONFIRMATION"

            print("PASS 6: MCP checkout preview")

            r = await http.post(
                "/api/commerce/checkout",
                headers=other_headers,
                json={
                    "confirmation_id":
                        preview["confirmation_id"]
                }
            )

            assert r.status_code == 400

            print("PASS 7: Cross-user confirmation rejected")

            order = await rest(
                "POST", "/checkout",
                json={
                    "confirmation_id":
                        preview["confirmation_id"]
                }
            )

            assert order["status"] == "PLACED"

            order_id = order["order_id"]

            print("PASS 8: MCP preview confirmed through REST")

            tracked = await mcp(
                "track_order",
                {"order_id": order_id}
            )

            assert tracked["order_id"] == order_id

            print("PASS 9: REST order trackable through MCP")

            history = await rest("GET", "/orders")

            assert any(
                o["order_id"] == order_id
                for o in history
            )

            print("PASS 10: Order history available")

            r = await http.get(
                f"/api/commerce/orders/{order_id}",
                headers=other_headers
            )

            assert r.status_code == 400

            print("PASS 11: Cross-user tracking rejected")

            cancelled = await rest(
                "POST",
                f"/orders/{order_id}/cancel"
            )

            assert cancelled["status"] == "CANCELLED"

            print("PASS 12: REST order cancellation")

            cart = await mcp("view_cart")

            assert not cart["items"]
            assert cart["cart_budget_limit"] is None

            print("PASS 13: Shared cart cleared")

        print("\nALL 13 COMMERCE INTEGRATION TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
