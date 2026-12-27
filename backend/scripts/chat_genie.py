import asyncio
import httpx
import json

from app.agent.memory import conversation_store
from app.agent.orchestrator import run_genie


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

        profile = await client.get(
            "http://127.0.0.1:5000/api/auth/me",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        profile.raise_for_status()
        user = profile.json()

    state = conversation_store.create(str(user["id"]))

    print("\n" + "=" * 45)
    print("TWIGGY GENIE - AI FOOD ASSISTANT")
    print("=" * 45)
    print("Profile: Pune | Vegetarian | No peanuts")
    print("Budget: Rs.300")
    print("Type exit to quit.\n")

    while True:

        message = input("You: ").strip()

        if message.lower() == "exit":
            break

        if not message:
            continue

        try:

            result = await run_genie(
                message, token, state
            )

            print("\nGenie:", result["reply"])

            print("\n--- Intelligence Console ---")

            print(json.dumps(
                result["tool_trace"],
                indent=2
            ))

            print("Model:", result["model"])
            print("Tokens:", result["total_tokens"])
            print("Latency:", result["latency_ms"], "ms")
            print(
                "Awaiting confirmation:",
                result["awaiting_confirmation"]
            )

            print("----------------------------\n")

        except Exception as error:

            print("ERROR:", repr(error))


asyncio.run(main())
