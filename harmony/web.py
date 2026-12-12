"""HTTP access with retries. Responses are held in memory only."""
import time

import requests

_session = requests.Session()
_session.headers["User-Agent"] = "omicsinharmony/1.0"


def request(method, url, attempts=4, **kwargs):
    for attempt in range(attempts):
        try:
            response = _session.request(method, url, timeout=120, **kwargs)
            if response.status_code < 500 and response.status_code != 429:
                response.raise_for_status()
                return response
            error = requests.HTTPError(f"HTTP {response.status_code}: {url}")
        except (requests.ConnectionError, requests.Timeout, requests.exceptions.ChunkedEncodingError) as exc:
            error = exc
        time.sleep(2 ** attempt)
    raise error


def get_json(url, **params):
    return request("GET", url, params=params or None).json()


def get_text(url):
    raw = request("GET", url).content
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")
