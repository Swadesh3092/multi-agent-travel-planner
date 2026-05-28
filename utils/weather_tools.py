import requests

WEATHER_CODE_MAP = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail"
}


def get_coordinates(destination):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": destination,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()

    if "results" not in data or not data["results"]:
        return None

    place = data["results"][0]
    return {
        "name": place["name"],
        "country": place.get("country", ""),
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "timezone": place.get("timezone", "auto")
    }


def get_weather_forecast(latitude, longitude, timezone="auto", forecast_days=5):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": timezone,
        "forecast_days": forecast_days
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()


def map_weather_codes(daily_data):
    mapped = []

    times = daily_data["time"]
    codes = daily_data["weather_code"]
    temp_max = daily_data["temperature_2m_max"]
    temp_min = daily_data["temperature_2m_min"]
    rain = daily_data["precipitation_sum"]

    for i in range(len(times)):
        mapped.append({
            "date": times[i],
            "condition": WEATHER_CODE_MAP.get(codes[i], f"Unknown code {codes[i]}"),
            "temp_max": temp_max[i],
            "temp_min": temp_min[i],
            "precipitation": rain[i]
        })

    return mapped


def generate_weather_advice(mapped_forecast):
    packing_tips = set()
    activity_advice = []

    for day in mapped_forecast:
        condition = day["condition"].lower()
        max_temp = day["temp_max"]
        min_temp = day["temp_min"]
        precipitation = day["precipitation"]

        if max_temp >= 28:
            packing_tips.add("Pack light, breathable clothing")
            packing_tips.add("Carry sunscreen, sunglasses, and a hat")

        if min_temp <= 15:
            packing_tips.add("Bring a light jacket or extra layer for cooler mornings and evenings")

        if precipitation > 0:
            packing_tips.add("Carry an umbrella or waterproof jacket")
            packing_tips.add("Wear water-resistant shoes")

        if "rain" in condition or "drizzle" in condition or "thunderstorm" in condition:
            activity_advice.append(f"{day['date']}: Prefer indoor attractions or flexible plans")
        else:
            activity_advice.append(f"{day['date']}: Good day for outdoor sightseeing")

    return {
        "packing_tips": sorted(packing_tips),
        "activity_advice": activity_advice
    }


if __name__ == "__main__":
    destination = "Kyoto"

    coords = get_coordinates(destination)
    print("Coordinates:", coords)

    if coords:
        forecast_data = get_weather_forecast(
            coords["latitude"],
            coords["longitude"],
            coords["timezone"]
        )

        mapped = map_weather_codes(forecast_data["daily"])
        advice = generate_weather_advice(mapped)

        print("\nMapped Forecast:")
        for day in mapped:
            print(day)

        print("\nPacking Tips:")
        for tip in advice["packing_tips"]:
            print("-", tip)

        print("\nActivity Advice:")
        for item in advice["activity_advice"]:
            print("-", item)