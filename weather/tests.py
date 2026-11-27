from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse


class WeatherHomeTests(TestCase):
    def test_get_renders_form(self):
        response = self.client.get(reverse("weather_home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Weather App")

    @patch("weather.views.urlopen")
    def test_post_returns_weather_data(self, urlopen):
        geocode_response = type("Response", (), {
            "read": lambda self: b'{"results":[{"name":"London","latitude":51.5,"longitude":-0.12}]}',
            "__enter__": lambda self: self,
            "__exit__": lambda self, *args: None,
        })()
        weather_response = type("Response", (), {
            "read": lambda self: b'{"current":{"temperature_2m":12.34,"relative_humidity_2m":70,"wind_speed_10m":8.21}}',
            "__enter__": lambda self: self,
            "__exit__": lambda self, *args: None,
        })()
        urlopen.side_effect = [geocode_response, weather_response]

        response = self.client.post(reverse("weather_home"), {"city": "London"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "London")
        self.assertContains(response, "12.3")
