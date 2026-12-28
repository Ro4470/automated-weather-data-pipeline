import json
import logging
import time

from urllib.error import HTTPError, URLError
from urllib.request import urlopen

API_URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=47.56"
    "&longitude=-52.71"
    "&hourly=temperature_2m,relative_humidity_2m,precipitation"
    "&forecast_days=1"
    "&timezone=America%2FSt_Johns"
)



def fetch_weather():
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            logging.info(
                "Fetching weather data: attempt %s/%s",
                attempt,
                max_attempts
            )

            with urlopen(API_URL, timeout=15) as response:
                weather_data = json.load(response)

            logging.info("Weather API request succeeded")
            return weather_data

        except HTTPError as error:
            # Retry server errors and rate limiting.
            if error.code != 429 and error.code < 500:
                logging.error(
                    "Non-retryable HTTP error: %s",
                    error.code
                )
                raise

            logging.warning(
                "Temporary HTTP error: %s",
                error.code
            )

        except (URLError, TimeoutError) as error:
            logging.warning(
                "Network error on attempt %s: %s",
                attempt,
                error
            )

        if attempt < max_attempts:
            delay = 2 ** attempt
            logging.info("Retrying in %s seconds", delay)
            time.sleep(delay)

    raise RuntimeError(
        "Weather API unavailable after 3 attempts"
    )



def transform_weather(weather_data):
    hourly = weather_data["hourly"]

    records = []

    for index in range(len(hourly["time"])):
        record = {
            "timestamp": hourly["time"][index],
            "temperature_c": hourly["temperature_2m"][index],
            "humidity_percent": hourly["relative_humidity_2m"][index],
            "precipitation_mm": hourly["precipitation"][index]
        }

        records.append(record)

    return records


def main():
    weather_data = fetch_weather()

    records = transform_weather(weather_data)

    print("Weather records retrieved:", len(records))

    for record in records[:5]:
        print(record)


if __name__ == "__main__":
    main()
