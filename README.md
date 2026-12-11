# emin-openweather

A small typed Python client for OpenWeather current weather data. Supports Python 3.10+.

Source code: https://github.com/Emin228/emin-openweather

## Installation

Once version 0.1.0 is published to TestPyPI, install dependencies from the main index and then install the test distribution without dependencies:

```sh
python -m pip install "requests>=2.32,<3"
python -m pip install --index-url https://test.pypi.org/simple/ --no-deps emin-openweather
```

For local development: `python -m pip install -e ".[dev]"`.

## Example

Create an API key at https://openweathermap.org/api and set the environment variable `OPENWEATHER_API_KEY`. Never commit the key.

```python
from emin_openweather import OpenWeatherClient, WeatherError

client = OpenWeatherClient()
try:
    weather = client.current("Moscow", units="metric", lang="ru")
    print(weather.city, weather.temperature, weather.humidity, weather.description)
except WeatherError as error:
    print(error)
```

`current(city, units="metric", lang="en")` returns an immutable `Weather` object. Invalid inputs raise `ValueError`; network, API and malformed-response errors raise `WeatherError`.

## Development

```sh
python -m unittest discover -s tests -v
python -m coverage run --source=emin_openweather -m unittest discover -s tests
python -m coverage report -m
python -m ruff check .
python -m mypy src
python -m build
python -m twine check dist/*
```

MIT license.
