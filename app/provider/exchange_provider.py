import json
from urllib.parse import urlencode
from urllib.request import urlopen


def fetch_latest_rate(base: str = "USD", target: str = "TRY") -> dict:
    query = urlencode({"from": base.upper().strip(), "to": target.upper().strip()})
    url = f"https://api.frankfurter.app/latest?{query}"
    with urlopen(url, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return payload