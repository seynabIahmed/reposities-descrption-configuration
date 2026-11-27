import json
from urllib.parse import urlencode
from urllib.request import urlopen

from django.shortcuts import render

from .forms import CityForm


def weather_home(request):
    weather_data = None
    error_message = None

    if request.method == "POST":
        form = CityForm(request.POST)
        if form.is_valid():
            city = form.cleaned_data["city"]
            try:
                geocode_url = "https://geocoding-api.open-meteo.com/v1/search?" + urlencode({
                    "name": city,
                    "count": 1,
                    "language": "en",
                    "format": "json",
                })
                with urlopen(geocode_url, timeout=10) as response:
                    locations = json.loads(response.read().decode("utf-8"))

                if not locations.get("results"):
                    error_message = "City not found. Please check the spelling and try again."
                else:
                    location = locations["results"][0]
                    weather_url = "https://api.open-meteo.com/v1/forecast?" + urlencode({
                        "latitude": location["latitude"],
                        "longitude": location["longitude"],
                        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
                    })
                    with urlopen(weather_url, timeout=10) as response:
                        forecast = json.loads(response.read().decode("utf-8"))

                    current = forecast["current"]
                    weather_data = {
                        "city": location["name"],
                        "temperature": round(current["temperature_2m"], 1),
                        "humidity": current["relative_humidity_2m"],
                        "wind": round(current["wind_speed_10m"], 1),
                    }
            except Exception:
                weather_data = None
                error_message = "Could not fetch weather for that city. Please try again."
    else:
        form = CityForm()

    return render(
        request,
        "weather/home.html",
        {
            "form": form,
            "weather_data": weather_data,
            "error_message": error_message,
        },
    )