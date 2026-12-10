"""
=========================================
JARVIS v12 - Tactical Network & Recon Plugin
Author : Abhay Singh
=========================================
"""
import re
import socket
import subprocess
import urllib.parse
import requests


def my_ip_info():
    try:
        # Local LAN IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        local_ip = "Unavailable"

    try:
        resp = requests.get("http://ip-api.com/json/", timeout=5).json()
        pub_ip = resp.get("query", "Unknown")
        isp = resp.get("isp", "Unknown ISP")
        city = resp.get("city", "")
        region = resp.get("regionName", "")
        return (
            f"Local IP is {local_ip}. Public IP is {pub_ip}, "
            f"routed via {isp} in {city}, {region}, sir."
        )
    except Exception:
        return f"Local LAN IP is {local_ip}, sir. External IP lookup timed out."


def scan_local_network():
    """Reads the Windows ARP table to list active devices on the local LAN."""
    try:
        output = subprocess.check_output(["arp", "-a"], text=True)
        entries = re.findall(r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F-]{17})\s+dynamic", output)
        if not entries:
            return "No active dynamic hosts detected on your local subnet, sir."

        lines = [f"{i}. IP: {ip}  |  MAC: {mac.upper()}" for i, (ip, mac) in enumerate(entries[:12], start=1)]
        return f"Detected {len(entries)} active devices on local network:\n" + "\n".join(lines)
    except Exception as e:
        return f"Network scan failed: {e}"


def check_port(arg: str = ""):
    """Usage: check port 192.168.1.1 80  OR  check port google.com 443"""
    parts = arg.strip().split()
    if len(parts) < 2 or not parts[1].isdigit():
        return "Specify host and port, sir. Example: check port google.com 443"

    host = parts[0]
    port = int(parts[1])

    try:
        with socket.create_connection((host, port), timeout=2.5):
            return f"Port {port} on {host} is OPEN and accepting connections, sir."
    except Exception:
        return f"Port {port} on {host} appears CLOSED or filtered."


def whois_lookup(domain: str = ""):
    domain = domain.strip().lower().replace("https://", "").replace("http://", "").split("/")[0]
    if not domain:
        return "Please provide a domain name for WHOIS recon, sir."

    try:
        url = f"https://rdap.org/domain/{urllib.parse.quote(domain)}"
        resp = requests.get(url, timeout=6)
        if resp.status_code != 200:
            return f"RDAP registry returned status {resp.status_code} for {domain}."

        data = resp.json()
        handle = data.get("ldhName", domain)
        status = ", ".join(data.get("status", ["unknown"])[:2])
        events = {e.get("eventAction"): e.get("eventDate", "")[:10] for e in data.get("events", [])}
        created = events.get("registration", "N/A")
        expires = events.get("expiration", "N/A")

        return (
            f"Recon report for {handle}: Status is {status}. "
            f"Registered on {created}, expires on {expires}."
        )
    except Exception as e:
        return f"WHOIS lookup error for {domain}: {e}"


def register(router):
    router.register("my ip", my_ip_info)
    router.register("what is my ip", my_ip_info)
    router.register("ip address", my_ip_info)
    router.register("scan network", scan_local_network)
    router.register("scan my network", scan_local_network)
    router.register("network scan", scan_local_network)
    router.register("check port", check_port, prefix=True)
    router.register("scan port", check_port, prefix=True)
    router.register("whois", whois_lookup, prefix=True)
    router.register("domain info", whois_lookup, prefix=True)
