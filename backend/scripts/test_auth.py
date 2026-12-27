import httpx

BASE_URL = "http://127.0.0.1:5000"

with httpx.Client(base_url=BASE_URL) as client:

    profile = {
        "diet": "veg",
        "allergens": ["peanut"],
        "city": "Pune",
        "budget": 500,
    }

    response1 = client.post(
        "/api/eval/token", json=profile
    )
    response1.raise_for_status()

    response2 = client.post(
        "/api/eval/token", json=profile
    )
    response2.raise_for_status()

    token1 = response1.json()["token"]
    token2 = response2.json()["token"]

    headers1 = {
        "Authorization": f"Bearer {token1}"
    }

    headers2 = {
        "Authorization": f"Bearer {token2}"
    }

    response1 = client.get(
        "/api/auth/me", headers=headers1
    )
    response1.raise_for_status()

    response2 = client.get(
        "/api/auth/me", headers=headers2
    )
    response2.raise_for_status()

    user1 = response1.json()
    user2 = response2.json()

    assert token1 != token2
    print("PASS: Unique evaluation tokens")

    assert user1["id"] != user2["id"]
    print("PASS: Independent user accounts")

    for user in (user1, user2):
        assert user["diet"] == "veg"
        assert user["allergens"] == ["peanut"]
        assert user["city"] == "Pune"
        assert user["budget"] == 500

    print("PASS: Dietary preferences preserved")
    print("PASS: Allergens preserved")
    print("PASS: City preserved")
    print("PASS: Budget preserved")

    response = client.get("/api/auth/me")
    assert response.status_code == 401
    print("PASS: Unauthorized access blocked")

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401
    print("PASS: Invalid token rejected")

    print("\nAll 8 authentication checks passed.")
