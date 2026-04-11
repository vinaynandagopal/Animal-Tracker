import os
import requests

FALLBACK_LAT = os.getenv("FALLBACK_LAT", "")
FALLBACK_LON = os.getenv("FALLBACK_LON", "")

def get_location_ip():
    """
    Return (lat, lon, source).
    Tries manual fallback first, then IP-based lookup via ipinfo.io.
    """

    # Manual fallback
    if FALLBACK_LAT and FALLBACK_LON:
        try:
            return float(FALLBACK_LAT), float(FALLBACK_LON), "manual"
        except Exception:
            pass

    # IP info lookup
    try:
        resp = requests.get("https://ipinfo.io/json", timeout=4)
        data = resp.json()
        if "loc" in data:
            lat, lon = data["loc"].split(",")
            return float(lat), float(lon), "ipinfo"
    except Exception:
        pass

    return None, None, "unknown"
