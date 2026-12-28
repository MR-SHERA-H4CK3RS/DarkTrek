#!/usr/bin/env python3
"""BlackTrack - educational IP lookup and consent-based browser diagnostics."""
import os
import sys
import time
import getpass

from colorama import Fore, Style, init

from modules.ip_lookup import lookup_ip
from modules.diagnostics import DiagnosticsServer

init(autoreset=True)

GREEN = Fore.LIGHTGREEN_EX
CYAN = Fore.LIGHTCYAN_EX
YELLOW = Fore.LIGHTYELLOW_EX
RED = Fore.LIGHTRED_EX
WHITE = Fore.WHITE
DIM = Style.DIM
RESET = Style.RESET_ALL


def banner():
    os.system("clear")
    print(GREEN + r"""
 ____  _            _    _____               _
| __ )| | __ _  ___| | _|_   _| __ __ _  ___| | __
|  _ \| |/ _` |/ __| |/ / | || '__/ _` |/ __| |/ /
| |_) | | (_| | (__|   <  | || | | (_| | (__|   <
|____/|_|\__,_|\___|_|\_\ |_||_|  \__,_|\___|_|\_\
""" + RESET)
    print(CYAN + "       NETWORK INTELLIGENCE & BROWSER DIAGNOSTICS")
    print(YELLOW + "       EDUCATIONAL TOOLKIT • TERMUX EDITION")
    print(GREEN + "━" * 58 + RESET)


def pause():
    input(WHITE + "\n[ Press Enter to return to menu ] " + RESET)


def main():
    diagnostics = None
    while True:
        banner()
        print(WHITE + "\n  [1] " + GREEN + "IP GEOLOCATION")
        print(WHITE + "  [2] " + GREEN + "CONSENT-BASED BROWSER DIAGNOSTICS")
        print(WHITE + "  [3] " + GREEN + "ABOUT / SAFETY")
        print(WHITE + "  [0] " + RED + "EXIT\n")
        choice = input(CYAN + "  blacktrack@termux " + WHITE + "» ").strip()

        if choice == "1":
            ip = input(YELLOW + "\n  Enter public IPv4/IPv6 address: " + RESET).strip()
            lookup_ip(ip)
            pause()
        elif choice == "2":
            if diagnostics and diagnostics.running:
                print(YELLOW + "\n[!] Diagnostics server is already running.")
                print(GREEN + "[+] Public URL: " + diagnostics.public_url)
                action = input("\n  Stop server? [y/N]: ").strip().lower()
                if action == "y":
                    diagnostics.stop()
                    diagnostics = None
                    print(GREEN + "[+] Server and tunnel stopped.")
                pause()
                continue

            token = getpass.getpass(YELLOW + "\n  Enter your ngrok Authtoken (input hidden): " + RESET).strip()
            if not token:
                print(RED + "[!] Empty token. Returning to menu.")
                pause()
                continue
            diagnostics = DiagnosticsServer(token)
            try:
                diagnostics.start()
                print(GREEN + "\n[+] Diagnostics server is running.")
                print(CYAN + "[+] Local address: " + WHITE + "http://127.0.0.1:8080")
                print(CYAN + "[+] Public HTTPS URL: " + GREEN + diagnostics.public_url)
                print(YELLOW + "\n[!] Share this URL only with people who expect the diagnostic test.")
                print(WHITE + "[i] Visitor data is submitted only after they review and accept the consent notice.")
                input(WHITE + "\n  Press Enter to stop the server and tunnel...")
            except Exception as exc:
                print(RED + f"\n[!] Could not start diagnostics: {exc}")
            finally:
                diagnostics.stop()
                diagnostics = None
                print(GREEN + "[+] Diagnostics server stopped.")
                pause()
        elif choice == "3":
            print(CYAN + "\nBLACKTRACK")
            print(WHITE + "An educational tool with two functions:")
            print(GREEN + " • Public IP geolocation using a third-party IP information API.")
            print(GREEN + " • Browser diagnostics submitted only after an explicit visitor action.")
            print(YELLOW + "\nLimitations and privacy:")
            print(WHITE + " • IP geolocation identifies an approximate network/ISP region, not a home address.")
            print(WHITE + " • Battery data may be unavailable in some browsers.")
            print(WHITE + " • Screen size and browser details are shared only after consent.")
            print(WHITE + " • Use the diagnostics page only with informed participants and on systems you are authorized to test.")
            pause()
        elif choice == "0":
            if diagnostics:
                diagnostics.stop()
            print(GREEN + "\n[+] Goodbye.")
            break
        else:
            print(RED + "\n[!] Invalid option.")
            time.sleep(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n" + YELLOW + "[!] Interrupted. Goodbye.")
