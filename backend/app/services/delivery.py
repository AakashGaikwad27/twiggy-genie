import math


def calculate_distance(
    lat1: float,
    lng1: float,
    lat2: float,
    lng2: float
) -> float:

    earth_radius = 6371

    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlng / 2) ** 2
    )

    a = min(1.0, max(0.0, a))

    distance = (
        2 * earth_radius
        * math.asin(math.sqrt(a))
    )

    return round(distance, 2)


def calculate_delivery_eta(
    distance_km: float,
    prep_minutes: int
) -> int:

    average_speed_kmph = 20
    pickup_buffer_minutes = 5

    travel_minutes = math.ceil(
        (distance_km / average_speed_kmph) * 60
    )

    return (
        prep_minutes
        + travel_minutes
        + pickup_buffer_minutes
    )