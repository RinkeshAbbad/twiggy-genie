import time
import json

from app.agent.client import client

models = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash"
]

prompt = """
Extract the food ordering requirements from this message:

"Bhai kuch spicy veg order karo, 300 ke andar,
30 minutes mein, peanuts nahi chahiye."

Return only a JSON object with these fields:
diet, max_budget, max_eta, allergens, min_spice.

Use a spice scale of 0 to 5.
"""

for model in models:

    print("\n" + "=" * 50)
    print("Testing:", model)

    start = time.perf_counter()

    try:

        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config={
                "temperature": 0,
                "response_mime_type": "application/json"
            }
        )

        elapsed = time.perf_counter() - start

        result = json.loads(response.text)

        print(json.dumps(result, indent=2))
        print("Latency:", round(elapsed, 2), "seconds")

        assert result["diet"] == "veg"
        assert result["max_budget"] == 300
        assert result["max_eta"] == 30
        assert "peanut" in [
            a.lower() for a in result["allergens"]
        ] or "peanuts" in [
            a.lower() for a in result["allergens"]
        ]
        assert 3 <= result["min_spice"] <= 5

        print("PASS: Intent understanding")

        if response.usage_metadata:
            print(
                "Total tokens:",
                response.usage_metadata.total_token_count
            )

    except Exception as error:

        print("FAIL:", type(error).__name__)
        print(str(error))

print("\nBenchmark completed.")
