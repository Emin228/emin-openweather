import os
import unittest
from unittest.mock import Mock, patch

import requests

from emin_openweather import OpenWeatherClient, Weather, WeatherError


class TestWeather(unittest.TestCase):
    def setUp(self):
        self.client = OpenWeatherClient("fake")

    def test_key_from_environment(self):
        with patch.dict(os.environ, {"OPENWEATHER_API_KEY": "example"}):
            OpenWeatherClient()

    def test_missing_key(self):
        with patch.dict(os.environ, {"OPENWEATHER_API_KEY": ""}):
            with self.assertRaises(ValueError):
                OpenWeatherClient()

    def test_bad_timeout(self):
        with self.assertRaises(ValueError):
            OpenWeatherClient("fake", timeout=0)

    @patch("emin_openweather.client.requests.get")
    def test_success(self, get):
        get.return_value.json.return_value = {
            "name": "Moscow", "main": {"temp": 12.5, "humidity": 70},
            "weather": [{"description": "clear sky"}],
        }
        self.assertEqual(self.client.current(" Moscow ", lang="ru"),
                         Weather("Moscow", 12.5, 70, "clear sky", "metric"))
        get.assert_called_once_with(
            self.client.endpoint,
            params={"q": "Moscow", "appid": "fake", "units": "metric", "lang": "ru"},
            timeout=10.0,
        )

    def test_bad_input(self):
        for city, units in [(" ", "metric"), ("Moscow", "invalid")]:
            with self.subTest(city=city, units=units), self.assertRaises(ValueError):
                self.client.current(city, units)

    @patch("emin_openweather.client.requests.get")
    def test_network_errors(self, get):
        for error in [requests.Timeout(), requests.ConnectionError(),
                      requests.HTTPError(response=Mock(status_code=401)), requests.HTTPError()]:
            with self.subTest(error=error), self.assertRaises(WeatherError):
                get.side_effect = error
                self.client.current("Moscow")

    @patch("emin_openweather.client.requests.get")
    def test_bad_json(self, get):
        get.return_value.json.side_effect = ValueError("invalid JSON")
        with self.assertRaises(WeatherError):
            self.client.current("Moscow")

    @patch("emin_openweather.client.requests.get")
    def test_malformed_data(self, get):
        for payload in [{}, [], {"name": "Moscow", "main": {}, "weather": []}]:
            with self.subTest(payload=payload), self.assertRaises(WeatherError):
                get.return_value.json.return_value = payload
                self.client.current("Moscow")
