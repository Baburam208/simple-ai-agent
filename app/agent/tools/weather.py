import httpx
from langchain_core.tools import tool


@tool
def get_weather(city: str) -> str:
    """Get the current temperature and wind speed for a city, e.g. 'Kathmandu'."""
    try:
        with httpx.Client(timeout=10) as client:
            geo = client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city, "count": 1},
            ).json()
            results = geo.get("results")
            if not results:
                return f"Could not find a city named '{city}'."

            place = results[0]
            weather = client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": place["latitude"],
                    "longitude": place["longitude"],
                    "current": "temperature_2m,wind_speed_10m",
                },
            ).json()

        current = weather["current"]
        return (
            f"{place['name']}, {place.get('country', '')}: "
            f"{current['temperature_2m']}°C, wind {current['wind_speed_10m']} km/h"
        )
    except httpx.HTTPError as exc:
        return f"Weather service error: {exc}"
    