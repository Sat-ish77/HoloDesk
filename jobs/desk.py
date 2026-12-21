"""
The same approval cards on the laptop: a small page at 127.0.0.1 only.

Its address carries a random token, and every button sends that token back, so
another website open in the browser can neither read the cards nor press them.
"""

from __future__ import annotations

import hmac
import html
import logging
import re
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

from . import kit
from .store import DATA, Store

logger = logging.getLogger(__name__)

PORT = 8791
ADDRESS = DATA / "desk_address.txt"
ALLOWED = re.compile(r"/(go|drop|prepare|edit|submit|skip|applied)_\d+( .{1,500})?|/hunt|1[ ).:].{1,2000}", re.S)
_STYLE = """body{font:16px/1.5 system-ui;max-width:860px;margin:32px auto;padding:0 16px;background:#f6f7f9;color:#1c2430}
article{background:#fff;border:1px solid #dde2ea;border-radius:10px;padding:20px;margin:16px 0}h2{margin:0 0 4px;font-size:20px}
p{margin:6px 0}pre{white-space:pre-wrap;font:15px/1.5 system-ui;background:#f6f7f9;padding:12px;border-radius:8px}
button{font:inherit;padding:8px 16px;border-radius:8px;border:1px solid #b8c1cf;background:#fff;margin-right:8px;cursor:pointer}
button.main{background:#1f5fbf;color:#fff;border-color:#1f5fbf}input{font:inherit;padding:7px;width:50%}
@media(prefers-color-scheme:dark){body{background:#12161c;color:#e6eaf0}article{background:#1b212a;border-color:#323b48}pre{background:#12161c}
button,input{background:#252d38;color:#e6eaf0;border-color:#445064}}"""


def page(store: Store, token: str, said: str = "") -> str:
    e = html.escape

    def button(command: str, label: str, main: str = "") -> str:
        return (f'<form method="post" style="display:inline"><input type="hidden" name="t" value="{token}"><input type="hidden" name="do" '
                f'value="{e(command)}"><button class="{main}">{label}</button></form>')
    cards = []
    for j in store.jobs("carded"):
        link, old = j.get("apply_url") or "", kit.stale(j.get("kit"))
        cards.append(
            f"<article><h2>{e(j['title'])}</h2><p>{e(j['company'])}, {e(j.get('location') or 'location not given')}</p>"
            f"<p>Match {j['score']['total']} of 100. Pay: {pay(j)}. Sponsorship: {e(j['score']['evidence'])}.</p><p>"
            + (f"<b>Prepare again: {e(old)}.</b> " if old else "") + "".join(f'<a href="/file?t={token}&amp;n={j["n"]}&amp;f={f}" target="_blank">{label}</a> &nbsp; ' for f, label in (("resume", "Resume"), ("letter", "Cover letter")) if not old)
            + (f'<a href="{e(link)}" target="_blank" rel="noreferrer">Job posting</a>' if link.startswith("https://") else "")
            + (f"</p><details><summary>Cover letter</summary><pre>{e(j['kit']['letter_text'])}</pre></details><p>" if not old else "</p><p>")
            + (button(f"/prepare_{j['n']}", "Prepare again", "main") if old else button(f"/go_{j['n']}", "Apply", "main")) + button(f"/drop_{j['n']}", "Skip") + button(f"/applied_{j['n']}", "I applied myself")
            + f'</p><form method="post"><input type="hidden" name="t" value="{token}"><input type="hidden" name="edit" value="{j["n"]}">'
              '<input name="change" aria-label="What to change" placeholder="resume 2, or: make the letter shorter"> <button>Edit</button></form></article>')
    return (f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>HoloDesk jobs</title><style>{_STYLE}</style>"
            f"<h1>Jobs waiting for you</h1>{f'<p><b>{e(said)}</b></p>' if said else ''}<p>Apply fills the form and shows you a picture on Telegram. "
            f"Nothing is sent until you tap submit there.</p>{''.join(cards) or '<p>No cards right now.</p>'}{button('/hunt', 'Look for more jobs')}")


def pay(job: dict) -> str:
    return f"from ${job['score']['salary']:,}" if job["score"].get("salary") else "not stated"


def serve(store: Store, act, port: int = PORT) -> ThreadingHTTPServer:
    """act(command) puts it in the same queue as a Telegram message."""
    token = secrets.token_urlsafe(24)

    class Handler(BaseHTTPRequestHandler):
        def _ok(self, sent: str) -> bool:
            good = hmac.compare_digest(sent.encode(), token.encode()) and self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"
            if not good:
                self._send(403, b"Open this page from HoloDesk: say \"show my job cards\".")
            return good

        def _send(self, code: int, body: bytes, kind: str = "text/html; charset=utf-8") -> None:
            self.send_response(code)
            for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("Referrer-Policy", "no-referrer"), ("Cache-Control", "no-store"),
                         ("X-Frame-Options", "DENY"), ("X-Content-Type-Options", "nosniff")):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlparse(self.path)
            asked = {k: v[0] for k, v in parse_qs(url.query).items()}
            if not self._ok(asked.get("t", "")):
                return
            if url.path == "/file":
                job = store.job(int(asked["n"])) if asked.get("n", "").isdigit() else None
                path = Path((job or {}).get("kit", {}).get(asked.get("f") if asked.get("f") in ("resume", "letter") else "", "") or "-")
                return self._send(200, path.read_bytes(), "application/pdf") if path.is_file() else self._send(404, b"Not here.")
            self._send(200, page(store, token, asked.get("said", "")).encode())

        def do_POST(self):
            sent = {k: v[0] for k, v in parse_qs(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 10_000)).decode()).items()}
            if not self._ok(sent.get("t", "")):
                return
            command = f"/edit_{sent['edit']} {sent.get('change', '')}" if "edit" in sent else sent.get("do", "")
            ok = bool(ALLOWED.fullmatch(command))
            if ok:
                act(command)
            self.send_response(303)
            self.send_header("Location", f"/?t={token}&said={quote('On it. The answer comes on Telegram.' if ok else 'I did not understand that.')}")
            self.end_headers()

        def log_message(self, *_):          # the address holds the token
            pass
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.address_text = f"http://127.0.0.1:{server.server_port}/?t={token}"
    threading.Thread(target=server.serve_forever, daemon=True, name="job-cards").start()
    return server
