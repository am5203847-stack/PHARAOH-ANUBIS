#!/usr/bin/env python3
# A89D — عودة الفرعون
# PHARAOH ANUBIS | Unified Authorized Security Engine
# Python 3.10+ | Termux / no root

import os
import sys
import json
import socket
import ssl
import subprocess
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)

GOLD = "\033[38;5;220m"
RED = "\033[38;5;196m"
CYAN = "\033[38;5;51m"
RESET = "\033[0m"

def banner():
    os.system("clear")
    print(GOLD + r"""
     /\                 A89D
    /  \      PHARAOH ANUBIS
   /____\       عودة الفرعون
  / ANUBIS\   UNIFIED ENGINE
 /__________\
""" + RESET)
    print(CYAN + "One core | Authorized operations | Local lab first" + RESET)

def ask_target():
    value = input("\nTarget (URL / hostname / IP): ").strip()
    if not value:
        raise ValueError("Target is required.")
    parsed = urlparse(value if "://" in value else "//" + value)
    host = parsed.hostname
    if not host:
        raise ValueError("Invalid target.")
    return value, host

def resolve_host(host):
    return sorted({item[4][0] for item in socket.getaddrinfo(host, None)})

def save_report(name, data):
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = REPORTS / f"{name}_{stamp}.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[+] Report saved: {path}")
    return path

def recon():
    raw, host = ask_target()
    try:
        ips = resolve_host(host)
        result = {"module": "RECON", "target": raw, "host": host,
                  "resolved_ips": ips, "time": datetime.now().isoformat()}
        print("[+] DNS:", ", ".join(ips))
        save_report("recon", result)
    except Exception as exc:
        print(RED + f"[!] Recon error: {exc}" + RESET)

def port_check():
    raw, host = ask_target()
    ports_text = input("Ports (comma-separated, default 80,443,8080): ").strip()
    ports = [int(x) for x in (ports_text or "80,443,8080").split(",")]
    if len(ports) > 30 or any(p < 1 or p > 65535 for p in ports):
        print(RED + "[!] Use up to 30 valid ports." + RESET)
        return
    print("[*] TCP connect checks; use only on systems you own or are authorized to test.")
    results = []
    for port in ports:
        sock = socket.socket()
        sock.settimeout(1.2)
        try:
            sock.connect((host, port))
            state = "open"
        except (OSError, socket.timeout):
            state = "closed_or_filtered"
        finally:
            sock.close()
        results.append({"port": port, "state": state})
        print(f"  {port}/tcp  {state}")
    save_report("ports", {"module": "NETWORK", "target": raw, "host": host,
                          "results": results, "time": datetime.now().isoformat()})

def http_check():
    raw, host = ask_target()
    url = raw if "://" in raw else "https://" + raw
    req = urllib.request.Request(url, headers={"User-Agent": "A89D-Authorized-Test/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            headers = dict(response.headers.items())
            result = {"module": "WEB", "url": url, "status": response.status,
                      "headers": headers, "time": datetime.now().isoformat()}
            print(f"[+] HTTP status: {response.status}")
            for key in ("Server", "Content-Type", "Strict-Transport-Security",
                        "Content-Security-Policy", "X-Frame-Options"):
                print(f"  {key}: {headers.get(key, 'not present')}")
            save_report("web", result)
    except urllib.error.HTTPError as exc:
        print(f"[!] HTTP status: {exc.code}")
    except Exception as exc:
        print(RED + f"[!] Web check error: {exc}" + RESET)

def lab_payload():
    print("\nA89D EXPLOITATION LAB")
    print("This module runs a harmless proof-of-control locally; it does not attack a remote host.")
    token = "A89D-LAB-" + datetime.now().strftime("%H%M%S")
    lab = ROOT / "lab"
    lab.mkdir(exist_ok=True)
    proof = lab / "proof.txt"
    proof.write_text(token + "\n", encoding="utf-8")
    observed = proof.read_text(encoding="utf-8").strip()
    result = {"module": "LAB_PROOF", "created_file": str(proof),
              "proof_token": observed, "verified": observed == token,
              "time": datetime.now().isoformat()}
    print("[+] Local lab proof:", "VERIFIED" if result["verified"] else "FAILED")
    save_report("lab_proof", result)

def password_audit():
    print("\nPASSWORD AUDIT (local only)")
    secret = input("Enter a test password (input is visible): ")
    score = 0
    score += len(secret) >= 12
    score += any(c.islower() for c in secret)
    score += any(c.isupper() for c in secret)
    score += any(c.isdigit() for c in secret)
    score += any(not c.isalnum() for c in secret)
    labels = ["Very weak", "Weak", "Fair", "Good", "Strong", "Strong"]
    print("[+] Estimated strength:", labels[score])
    save_report("password_audit", {"module": "PASSWORD_AUDIT",
        "length": len(secret), "score": score, "rating": labels[score],
        "time": datetime.now().isoformat()})
    secret = None

def show_reports():
    files = sorted(REPORTS.glob("*.json"))
    if not files:
        print("\nNo reports yet.")
        return
    print("\nRecent reports:")
    for item in files[-10:]:
        print(" -", item.name)

def main():
    while True:
        banner()
        print("""
 [1] Recon / DNS
 [2] Network TCP checks
 [3] Web security posture
 [4] Exploitation Lab (local proof)
 [5] Password audit (local)
 [6] View reports
 [0] Exit
""")
        choice = input("A89D > ").strip()
        if choice == "1":
            recon()
        elif choice == "2":
            port_check()
        elif choice == "3":
            http_check()
        elif choice == "4":
            lab_payload()
        elif choice == "5":
            password_audit()
        elif choice == "6":
            show_reports()
        elif choice == "0":
            print("A89D: The Pharaoh returns.")
            break
        else:
            print("[!] Unknown option.")
        input("\nPress Enter to return to A89D...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nA89D stopped.")
