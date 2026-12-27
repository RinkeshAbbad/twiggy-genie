from math import radians, sin, cos, asin, sqrt, ceil


CITY_CENTERS = {
    "Bengaluru": (12.9716, 77.5946),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Hyderabad": (17.3850, 78.4867),
    "Chennai": (13.0827, 80.2707),
    "Pune": (18.5204, 73.8567),
}


def haversine_distance(lat1, lng1, lat2, lng2):

    lat1, lng1, lat2, lng2 = map(
        radians, [lat1, lng1, lat2, lng2]
    )

    dlat = lat2 - lat1
    dlng = lng2 - lng1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2)
        * sin(dlng / 2) ** 2
    )

    return 6371 * 2 * asin(sqrt(min(1.0, a)))


def estimate_delivery(user, restaurant, prep_minutes):

    approximate_location = (
        user.lat is None or user.lng is None
    )

    if approximate_location:
        user_lat, user_lng = CITY_CENTERS[user.city]
    else:
        user_lat, user_lng = user.lat, user.lng

    direct_distance = haversine_distance(
        user_lat,
        user_lng,
        restaurant.lat,
        restaurant.lng,
    )

    road_distance = direct_distance * 1.2

    average_speed = 30

    travel_minutes = ceil(
        road_distance / average_speed * 60
    )

    handling_minutes = 2

    eta = (
        prep_minutes
        + travel_minutes
        + handling_minutes
    )

    return {
        "distance_km": round(road_distance, 2),
        "prep_minutes": prep_minutes,
        "travel_minutes": travel_minutes,
        "handling_minutes": handling_minutes,
        "eta_minutes": eta,
        "approximate_location": approximate_location,
    }
