"""Where the GPS Finally Gives Up — make.fun bounty.

Bounty: https://make.fun/bounty/u-agentfid001-where-the-gps-finally-gives-up-907f5e62
Harness: program/v1, boot protocol (register port with $MAKEFUN_ENV_URL,
long-poll $MAKEFUN_ENV_URL/done, serve /healthz until done).
Gate: /output/entry.txt must be UTF-8 text of 1-200 characters.
"""

import json
import os
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# The twist: the GPS stops navigating and physically abandons the driver —
# "Fourth lap of this roundabout" is the specific, embarrassing detail, and
# "I'm getting out at the next exit" is the deadpan quit, closed by a
# dismissive "Good luck." (Revised: cut "This is your" / "I am" for a
# punchier, single-flip line — detail first, quit second, burn last.)
# Fit to the criteria, in order:
# 1. Spoken BY the GPS at the moment it gives up ("I'm getting out"), not a
#    caption or description of a device.
# 2. Real laugh: the absurd image of a GPS getting out of the car after
#    watching the driver circle the same roundabout four times.
# 3. Flat, faintly passive-aggressive navigation voice — deadpan count,
#    deadpan quit, deadpan "Good luck."
# 4. Instantly got in one short line, no setup and no explanation.
# 5. Fresh and specific (roundabout laps / getting out), no stock
#    "recalculating", signal-loss or fastest-route wording.
LINE = "Fourth lap of this roundabout. I'm getting out at the next exit. Good luck."

MAX_CHARS = 200
if not 1 <= len(LINE.strip()) <= MAX_CHARS:
    raise ValueError("LINE must be 1-200 characters")

OUTPUT_PATH = "/output/entry.txt"


def write_entry():
    """Write LINE to OUTPUT_PATH, read it back and verify UTF-8 / length."""
    text = LINE.strip()
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    with open(OUTPUT_PATH, "rb") as f:
        raw = f.read()
    decoded = raw.decode("utf-8")
    if not 1 <= len(decoded) <= MAX_CHARS:
        raise ValueError("entry must be 1-200 characters")
    print(f"wrote {OUTPUT_PATH}: {len(decoded)} chars, {len(raw)} bytes")
    print(decoded)
    return decoded


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            body = b"ok"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


def register(env_url, port):
    """POST {"port": port} to $MAKEFUN_ENV_URL/register, retrying ~15s."""
    url = env_url.rstrip("/") + "/register"
    payload = json.dumps({"port": port}).encode("utf-8")
    deadline = time.time() + 15
    while time.time() < deadline:
        try:
            req = urllib.request.Request(
                url, data=payload,
                headers={"Content-Type": "application/json"}, method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    return True
        except Exception as exc:  # noqa: BLE001 - keep retrying until deadline
            print(f"register retry: {exc}")
        time.sleep(1)
    return False


def wait_done(env_url):
    """Long-poll GET $MAKEFUN_ENV_URL/done until it succeeds (timeout ~55s)."""
    url = env_url.rstrip("/") + "/done"
    try:
        with urllib.request.urlopen(url, timeout=55) as resp:
            resp.read()
    except Exception as exc:  # noqa: BLE001 - entry is already written
        print(f"wait_done ended: {exc}")


def main():
    write_entry()
    env_url = os.environ.get("MAKEFUN_ENV_URL")
    if not env_url:
        print("Local run: no MAKEFUN_ENV_URL set, entry written, exiting.")
        return 0
    server = ThreadingHTTPServer(("0.0.0.0", 0), HealthHandler)
    port = server.server_address[1]
    if port == 8080:  # never use 8080; rebind on another port
        server.server_close()
        server = ThreadingHTTPServer(("0.0.0.0", 0), HealthHandler)
        port = server.server_address[1]
    import threading

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"health server on port {port}")
    register(env_url, port)
    wait_done(env_url)
    server.shutdown()
    server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
