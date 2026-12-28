import ipaddress
import requests
from colorama import Fore, Style

GREEN = Fore.LIGHTGREEN_EX
CYAN = Fore.LIGHTCYAN_EX
YELLOW = Fore.LIGHTYELLOW_EX
RED = Fore.LIGHTRED_EX
WHITE = Fore.WHITE


def lookup_ip(value: str) -> None:
    """Look up approximate public-IP network/geolocation metadata."""
    try:
        address = ipaddress.ip_address(value)
    except ValueError:
        print(RED + "[!] Invalid IPv4 or IPv6 address.")
        return

    if not address.is_global:
        print(RED + "[!] Please enter a globally routable public IP address.")
        return

    print(YELLOW + "\n[+] Querying IP information service...")
    try:
        response = requests.get(
            f"https://ipapi.co/{address}/json/",
            timeout=12,
            headers={"User-Agent": "BlackTrack-Educational/1.0"},
        )
        response.raise_for_status()
        data = response.json()
        if data.get("error"):
            print(RED + "[!] Lookup service returned: " + str(data.get("reason", "unknown error")))
            return

        fields = [
            ("IP ADDRESS", data.get("ip")),
            ("ISP / ORGANIZATION", data.get("org")),
            ("ASN", data.get("asn")),
            ("COUNTRY", data.get("country_name")),
            ("REGION", data.get("region")),
            ("CITY", data.get("city")),
            ("POSTAL CODE", data.get("postal")),
            ("APPROX. LATITUDE", data.get("latitude")),
            ("APPROX. LONGITUDE", data.get("longitude")),
            ("TIMEZONE", data.get("timezone")),
        ]
        print(GREEN + "\n┏" + "━" * 54 + "┓")
        print(CYAN + "┃              IP GEOLOCATION RESULTS                 ┃")
        print(GREEN + "┣" + "━" * 54 + "┫")
        for label, value in fields:
            print(WHITE + f"┃ {label:<21}: {str(value or 'Not available'):<29}┃")
        print(GREEN + "┗" + "━" * 54 + "┛")
        print(YELLOW + "[i] Location is approximate and may represent the ISP gateway/registration area.")
    except requests.RequestException as exc:
        print(RED + f"[!] Network/API error: {exc}")
    except (ValueError, TypeError):
        print(RED + "[!] The lookup service returned an unexpected response.")
