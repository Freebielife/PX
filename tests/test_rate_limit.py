import unittest
from urllib.error import HTTPError
from unittest.mock import patch
import assets


class RateLimitTests(unittest.TestCase):
    def test_server_cooldown_is_honored(self):
        error = HTTPError('https://tonapi.io', 429, 'rate limited', {'Retry-After': '45'}, None)
        with patch.object(assets, 'urlopen', side_effect=error), patch.object(assets.time, 'sleep') as sleep:
            with self.assertRaises(HTTPError):
                assets.fetch('/test', attempts=2)
            sleep.assert_called_once_with(45)

    def test_long_cooldown_defers_request(self):
        error = HTTPError('https://tonapi.io', 429, 'rate limited', {'Retry-After': '240'}, None)
        with patch.object(assets, 'urlopen', side_effect=error) as request, patch.object(assets.time, 'sleep') as sleep:
            with self.assertRaises(HTTPError):
                assets.fetch('/test')
            self.assertEqual(request.call_count, 1)
            sleep.assert_not_called()
