import unittest
from unittest.mock import Mock, patch

import app


class WeatherAppTests(unittest.TestCase):
    def test_weather_response_keeps_the_entered_city_name(self):
        geocoding_response = Mock()
        geocoding_response.json.return_value = [{"lat": 35.0, "lon": 139.0}]
        weather_response = Mock()
        weather_response.json.return_value = {
            "main": {
                "temp": 20,
                "feels_like": 19,
                "temp_min": 18,
                "temp_max": 22,
                "pressure": 1012,
                "humidity": 60,
            },
            "weather": [{"description": "clear sky"}],
            "sys": {"country": "JP"},
            "name": "Tokyo",
        }

        with patch.object(app, "api_key", "test-key"), patch.object(
            app.requests, "get", side_effect=[geocoding_response, weather_response]
        ):
            response = app.app.test_client().get("/api/weather?city=tokyo")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["city"], "tokyo")


if __name__ == "__main__":
    unittest.main()
