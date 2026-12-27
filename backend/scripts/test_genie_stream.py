import asyncio
import json
import httpx


async def main():

    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:5000",
        timeout=120
    ) as http:

        response = await http.post(
            "/api/eval/token",
            json={
                "city": "Pune",
                "diet": "veg",
                "allergens": ["peanut"],
                "budget": 300
            }
        )

        response.raise_for_status()

        token = response.json()["token"]

        headers = {
            "Authorization": f"Bearer {token}"
        }

        received = []
        final = None
        event = None

        async with http.stream(
            "POST",
            "/api/genie/stream",
            headers=headers,
            json={
                "message": (
                    "Find me spicy vegetarian food "
                    "under 300 rupees, within 30 minutes, "
                    "without peanuts."
                )
            }
        ) as stream:

            stream.raise_for_status()

            async for line in stream.aiter_lines():

                if line.startswith("event: "):
                    event = line[7:]

                elif line.startswith("data: "):

                    data = json.loads(line[6:])

                    received.append(event)

                    print(
                        f"\n[{event}]",
                        json.dumps(
                            data,
                            indent=2,
                            ensure_ascii=False
                        )
                    )

                    if event == "final":
                        final = data

                    if event == "error":
                        raise AssertionError(data)

        assert "conversation" in received
        print("\nPASS 1: Conversation initialized")

        assert "status" in received
        print("PASS 2: Live status received")

        assert "tool_start" in received
        print("PASS 3: Tool execution started")

        assert "tool_end" in received
        print("PASS 4: Tool execution completed")

        assert final and final["reply"]
        print("PASS 5: Final response received")

        assert final["tool_trace"]
        print("PASS 6: Actual execution trace available")

        conversation_id = final["conversation_id"]

        other = await http.post(
            "/api/eval/token",
            json={
                "city": "Pune",
                "diet": "veg",
                "budget": 500
            }
        )

        other.raise_for_status()

        denied = await http.post(
            "/api/genie/chat",
            headers={
                "Authorization":
                    f"Bearer {other.json()['token']}"
            },
            json={
                "conversation_id": conversation_id,
                "message": "Show the conversation"
            }
        )

        assert denied.status_code == 404

        print("PASS 7: Conversation ownership enforced")

        print("\nALL 7 GENIE STREAM TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
