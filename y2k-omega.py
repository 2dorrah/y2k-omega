#!/usr/bin/env python3
"""
Y2K ASCENSION — standalone local host
Python 3.9+, standard library only.

Default: binds to 127.0.0.1 (local machine only).
Optional LAN mode: --lan binds to 0.0.0.0; use only on a trusted network.
This is a local dashboard/API scaffold, not an autonomous AI agent.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse
import argparse
import hashlib
import hmac
import json
import os
import secrets
import socket
import sys

APP_NAME = "Y2K ASCENSION"
DEFAULT_PORT = 8000
DATA_DIR = Path.home() / ".y2k_ascension"
AUDIT_FILE = DATA_DIR / "audit.jsonl"

MODULES = [
    {"id": "omega", "name": "OMEGA Integration", "role": "Subsystem coordination", "status": "scaffold"},
    {"id": "nexus", "name": "NEXUS Cognition", "role": "Analysis and synthesis", "status": "scaffold"},
    {"id": "aegis", "name": "AEGIS Coordination", "role": "Multi-agent coordination", "status": "scaffold"},
    {"id": "evolve", "name": "EVOLVE Optimization", "role": "Feedback and improvement proposals", "status": "scaffold"},
    {"id": "sentinel", "name": "SENTINEL Defense", "role": "Defensive event review", "status": "scaffold"},
    {"id": "guardian", "name": "GUARDIAN Resilience", "role": "Health and recovery planning", "status": "scaffold"},
    {"id": "ascension", "name": "ASCENSION Orchestrator", "role": "Unified status and governance", "status": "scaffold"},
]

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Y2K ASCENSION</title>
<style>
:root{color-scheme:dark}*{box-sizing:border-box}
body{margin:0;background:#0c111b;color:#e8eef9;font:16px system-ui,sans-serif}
main{max-width:850px;margin:0 auto;padding:28px 16px 60px}
header{padding:24px 0 14px;border-bottom:1px solid #29354a}
h1{letter-spacing:.08em;margin:0;font-size:clamp(1.7rem,5vw,2.7rem)}
.sub{color:#9aa9c1;margin-top:8px}
.panel{background:#141d2b;border:1px solid #29354a;border-radius:14px;padding:18px;margin-top:18px}
input,button{font:inherit;border-radius:9px;padding:11px 13px}
input{width:min(100%,420px);background:#0c111b;color:#fff;border:1px solid #52627b}
button{background:#d9e6ff;color:#111827;border:0;font-weight:650;cursor:pointer}
pre{white-space:pre-wrap;overflow-wrap:anywhere;color:#c8d7ed}
small{color:#9aa9c1}.tag{display:inline-block;padding:4px 9px;border-radius:99px;background:#233b32;color:#9be0b4;font-size:.8rem}
</style>
</head>
<body><main>
<header><span class="tag">LOCAL HOST</span><h1>Y2K ASCENSION</h1>
<div class="sub">Private operator console · Standalone Python host</div></header>
<section class="panel">
<h2>Operator connection</h2>
<p><small>Enter the access token printed when the server starts.</small></p>
<input id="token" type="password" autocomplete="off" placeholder="Operator access token">
<button onclick="connect()">Connect</button>
</section>
<section class="panel"><h2>System status</h2><pre id="status">Not connected.</pre></section>
<section class="panel"><h2>Operator event log</h2>
<input id="event" maxlength="160" placeholder="Describe an event to record">
<button onclick="recordEvent()">Record event</button>
<pre id="result"></pre></section>
<section class="panel"><small>Safety: this host does not execute shell commands, modify the operating system, or run autonomous agents. Module entries are integration placeholders.</small></section>
</main>
<script>
let token="";
async function api(path,method="GET",body=null){
 const headers={"Authorization":"Bearer "+token};
 if(body!==null)headers["Content-Type"]="application/json";
 const r=await fetch(path,{method,headers,body:body===null?null:JSON.stringify(body)});
 const data=await r.json(); if(!r.ok)throw new Error(data.error||("HTTP "+r.status));return data;
}
async function connect(){
 token=document.getElementById("token").value;
 try{const [s,m]=await Promise.all([api("/api/status"),api("/api/modules")]);
 document.getElementById("status").textContent=JSON.stringify({status:s,modules:m.modules},null,2);}
 catch(e){document.getElementById("status").textContent="Connection failed: "+e.message;}
}
async function recordEvent(){
 try{const a=await api("/api/events","POST",{event:document.getElementById("event").value});
 document.getElementById("result").textContent=JSON.stringify(a,null,2);}
 catch(e){document.getElementById("result").textContent="Could not record: "+e.message;}
}
</script></body></html>"""

def get_lan_ip():
    """Best-effort LAN address discovery without sending application data."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # UDP connect obtains the selected local interface; no packet is sent.
        sock.connect(("192.0.2.1", 80))
        return sock.getsockname()[0]
    except OSError:
        try:
            return socket.gethostbyname(socket.gethostname())
        except OSError:
            return "127.0.0.1"
    finally:
        sock.close()

def write_audit(event, detail=""):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
        "detail": detail[:200],
    }
    with AUDIT_FILE.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")

class Y2KHandler(BaseHTTPRequestHandler):
    server_version = "Y2K-ASCENSION/1.0"
    token = ""

    def log_message(self, fmt, *args):
        # Avoid logging authorization headers or request bodies.
        sys.stdout.write("%s - %s\n" % (self.address_string(), fmt % args))

    def send_json(self, code, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'")
        self.end_headers()
        self.wfile.write(raw)

    def authorized(self):
        supplied = self.headers.get("Authorization", "")
        expected = "Bearer " + self.token
        return hmac.compare_digest(supplied.encode(), expected.encode())

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            return self.send_json(200, {"ok": True, "service": "y2k-ascension-local"})
        if path == "/":
            raw = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            return self.wfile.write(raw)
        if not self.authorized():
            return self.send_json(401, {"error": "authentication_required"})
        if path == "/api/status":
            return self.send_json(200, {
                "application": APP_NAME,
                "status": "running",
                "mode": "local_operator_console",
                "modules_registered": len(MODULES),
                "implementation_note": "Module registry is a scaffold; no autonomous agents are running."
            })
        if path == "/api/modules":
            return self.send_json(200, {"modules": MODULES})
        return self.send_json(404, {"error": "not_found"})

    def do_POST(self):
        path = urlparse(self.path).path
        if not self.authorized():
            return self.send_json(401, {"error": "authentication_required"})
        if path != "/api/events":
            return self.send_json(404, {"error": "not_found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 4096:
                return self.send_json(400, {"error": "invalid_content_length"})
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            event = str(payload.get("event", "")).strip()
            if not event or len(event) > 160:
                return self.send_json(400, {"error": "event_required_max_160_chars"})
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            return self.send_json(400, {"error": "invalid_json"})
        write_audit("operator_event", event)
        return self.send_json(201, {"recorded": True, "event": event,
                                    "note": "Logged only; no system action was executed."})

def main():
    parser = argparse.ArgumentParser(description="Run the Y2K ASCENSION local operator host.")
    parser.add_argument("--host", default="127.0.0.1",
                        help="Bind address (default 127.0.0.1).")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--lan", action="store_true",
                        help="Bind to all interfaces (0.0.0.0); trusted LAN only.")
    args = parser.parse_args()

    if not (1 <= args.port <= 65535):
        parser.error("--port must be between 1 and 65535")
    bind_host = "0.0.0.0" if args.lan else args.host
    if not args.lan and bind_host not in ("127.0.0.1", "localhost", "::1"):
        parser.error("Non-loopback bind requires --lan; default is localhost only.")

    token = os.environ.get("Y2K_OPERATOR_TOKEN") or secrets.token_urlsafe(32)
    if len(token) < 32:
        parser.error("Y2K_OPERATOR_TOKEN must be at least 32 characters.")
    Y2KHandler.token = token
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    server = ThreadingHTTPServer((bind_host, args.port), Y2KHandler)
    server.daemon_threads = True
    write_audit("host_start", "bind=%s port=%d" % (bind_host, args.port))

    print("\n" + "=" * 56)
    print("  Y2K ASCENSION — LOCAL HOST")
    print("=" * 56)
    print("  Status: RUNNING")
    print("  Local URL: http://127.0.0.1:%d/" % args.port)
    if args.lan:
        print("  LAN URL:   http://%s:%d/" % (get_lan_ip(), args.port))
        print("  WARNING: reachable by devices allowed through your firewall.")
    print("  Access token (copy into dashboard):")
    print("  " + token)
    print("  Audit log: " + str(AUDIT_FILE))
    print("  Stop with Ctrl+C")
    print("=" * 56 + "\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Y2K ASCENSION...")
    finally:
        write_audit("host_stop", "normal shutdown")
        server.server_close()

if __name__ == "__main__":
    main()
