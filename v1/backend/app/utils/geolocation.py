import requests

def get_country_from_ip(ip: str) -> str:
    # For localhost/private IPs, return "Unknown"
    if ip.startswith("127.") or ip.startswith("192.168.") or ip == "::1":
        return "Unknown"
    # Use a free API (ip-api.com)
    try:
        response = requests.get(f"http://ip-api.com/json/{ip}?fields=countryCode", timeout=2)
        data = response.json()
        return data.get("countryCode", "Unknown")
    except Exception:
        return "Unknown"