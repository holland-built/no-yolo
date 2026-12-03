#!/usr/bin/env python3
"""Tell the user something went wrong: a Mac notification with a sound, and a phone push.

The phone push goes through Home Assistant's `notify.mobile_app_not_yours`, the same path the
certificate alerts use. Its address and token come from the Home Assistant project's `.ha_env`
(HA_URL, HA_TOKEN). Apple's curl sends it, because macOS blocks other programs started from Claude
Code from reaching home-network addresses.

Usage: python3 -I alert.py "<title>" "<message>"    (exits 0 even if a channel fails)
"""
import json
import os
import subprocess
import sys

HA_ENV = os.path.expanduser("~/AI/Home Assistant/.ha_env")
HA_SERVICE = "notify/mobile_app_not_yours"


def mac(title, message):
    script = (f"display notification {json.dumps(message)} with title {json.dumps(title)} "
              'sound name "Basso"')
    try:
        return subprocess.run(["/usr/bin/osascript", "-e", script], check=False,
                              timeout=15).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def ha_settings():
    settings = {}
    try:
        with open(HA_ENV) as f:
            for line in f:
                key, sep, value = line.strip().partition("=")
                if sep:
                    settings[key.strip()] = value.strip().strip('"').strip("'")
    except OSError:
        return None, None
    return settings.get("HA_URL"), settings.get("HA_TOKEN")


def phone(title, message):
    url, token = ha_settings()
    if not url or not token:
        return False
    body = json.dumps({"title": title, "message": message})
    # The token goes in through stdin as a curl config line, so it never shows in `ps`.
    config = f'header = "Authorization: Bearer {token}"\n'
    try:
        result = subprocess.run(
        ["/usr/bin/curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "10",
         "-K", "-", "-H", "Content-Type: application/json", "--data-binary", body,
         f"{url.rstrip('/')}/api/services/{HA_SERVICE}"],
        input=config, capture_output=True, text=True, check=False, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return False
    return result.stdout.strip() == "200"


def send(title, message):
    """Send on both channels. Returns (mac_ok, phone_ok)."""
    return mac(title, message), phone(title, message)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    ok_mac, ok_phone = send(sys.argv[1], sys.argv[2])
    print(f"mac={'sent' if ok_mac else 'failed'} phone={'sent' if ok_phone else 'failed'}")
