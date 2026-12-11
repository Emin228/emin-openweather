"""Current weather via the OpenWeather API."""
from dataclasses import dataclass
import os

import requests


class WeatherError(Exception):
    """The service could not provide valid weather data."""


@dataclass(frozen=True)
class Weather:
    city: str
    temperature: float
    humidity: int
    description: str
    units: str


class OpenWeatherClient:
    """Fetch current weather using an explicit key or OPENWEATHER_API_KEY."""

    endpoint = "https://api.openweathermap.org/data/2.5/weather"

    def __init__(self, api_key: str | None = None, timeout: float = 10.0) -> None:
        self._api_key = (api_key or os.getenv("OPENWEATHER_API_KEY", "")).strip()
        if not self._api_key:
            raise ValueError("An OpenWeather API key is required")
        if timeout <= 0:
            raise ValueError("Timeout must be positive")
        self._timeout = timeout

    def current(self, city: str, units: str = "metric", lang: str = "en") -> Weather:
        """Return current weather for a city; metric, imperial or standard units."""
        if not city.strip():
            raise ValueError("City must not be empty")
        if units not in {"metric", "imperial", "standard"}:
            raise ValueError("Unsupported units")
        try:
            response = requests.get(
                self.endpoint,
                params={"q": city.strip(), "appid": self._api_key, "units": units, "lang": lang},
                timeout=self._timeout,
            )
            response.raise_for_status()
            data = response.json()
        except requests.Timeout:
            raise WeatherError("Weather request timed out") from None
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            raise WeatherError(f"OpenWeather HTTP error: {status}") from None
        except (requests.RequestException, ValueError):
            raise WeatherError("Could not retrieve weather data") from None
        try:
            if not isinstance(data, dict):
                raise TypeError("Expected an object")
            return Weather(
                city=str(data["name"]),
                temperature=float(data["main"]["temp"]),
                humidity=int(data["main"]["humidity"]),
                description=str(data["weather"][0]["description"]),
                units=units,
            )
        except (KeyError, IndexError, TypeError, ValueError):
            raise WeatherError("Unexpected OpenWeather response format") from None
