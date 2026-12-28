
import io
import json
import sys
import unittest

from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

# Allow tests to import files inside src/
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from fetch_weather import fetch_weather, transform_weather


# Small, controlled response for our tests.
SAMPLE_WEATHER = {
    "hourly": {
        "time": [
            "2026-12-27T00:00",
            "2026-12-27T01:00"
        ],
        "temperature_2m": [1.0, 2.5],
        "relative_humidity_2m": [79, 82],
        "precipitation": [0.0, 0.3]
    }
}


def fake_api_response():
    # Convert our Python dictionary into JSON bytes.
    json_bytes = json.dumps(SAMPLE_WEATHER).encode("utf-8")
    return io.BytesIO(json_bytes)


class TestWeatherPipeline(unittest.TestCase):

    def test_transform_weather(self):
        records = transform_weather(SAMPLE_WEATHER)

        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["temperature_c"], 1.0)
        self.assertEqual(records[1]["humidity_percent"], 82)
        self.assertEqual(records[1]["precipitation_mm"], 0.3)

    def test_api_success(self):
        with patch(
            "fetch_weather.urlopen",
            return_value=fake_api_response()
        ) as mock_urlopen:

            result = fetch_weather()

        self.assertEqual(result, SAMPLE_WEATHER)
        self.assertEqual(mock_urlopen.call_count, 1)

    def test_api_retry_then_success(self):
        with patch(
            "fetch_weather.urlopen",
            side_effect=[
                URLError("Temporary network failure"),
                URLError("Temporary network failure"),
                fake_api_response()
            ]
        ) as mock_urlopen:

            # Avoid actually waiting during tests.
            with patch("fetch_weather.time.sleep") as mock_sleep:
                result = fetch_weather()

        self.assertEqual(result, SAMPLE_WEATHER)
        self.assertEqual(mock_urlopen.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    def test_api_all_attempts_fail(self):
        with patch(
            "fetch_weather.urlopen",
            side_effect=URLError("Network unavailable")
        ) as mock_urlopen:

            with patch("fetch_weather.time.sleep"):
                with self.assertRaises(RuntimeError):
                    fetch_weather()

        self.assertEqual(mock_urlopen.call_count, 3)


if __name__ == "__main__":
    unittest.main()
