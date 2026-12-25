#!/usr/bin/env python3
"""BUJANG — personal agent Indonesia (Hack-mas Fly.io). Stdlib only, port 8080.
Connector: set GATEWAY_URL=http://sprite.internal/v1/gateway/<provider>/<connection_id>
(Sprites 2) — key never enters the Sprite. Without it, runs in demo mode."""
import json, os, random, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

GATEWAY = os.environ.get("GATEWAY_URL", "").rstrip("/")
BOUNTIES = [
    {"name": "Desk Sharpe", "prize": "$250", "deadline": "31 Dec", "fee": "none", "verdict": "GASS"},
    {"name": "Desk Rego", "prize": "$251", "deadline": "1 Jan", "fee": "$0.25", "verdict": "tanya dulu"},
    {"name": "BotArena", "prize": "$28 vs 7,356 entries", "deadline": "28 Dec", "fee": "none", "verdict": "SKIP"},
    {"name": "Ranked-only $100", "prize": "$0 dari sesi ini", "deadline": "-", "fee": "-", "verdict": "SKIP"},
]
STORIES = [
    ("Tukar kado kantor, semua dapat mug. Tahun depan mug-nya ditukar lagi.", "Office gift exchange: everyone got a mug. Next year the mugs get re-gifted."),
    ("Nastar tinggal 3, katanya buat tamu. Tamunya aku sendiri.", "Only 3 nastar cookies left, 'for guests'. I am the guest."),
    ("Smartwatch bilang 10.000 langkah. Itu langkah ke dapur semua.", "My smartwatch says 10,000 steps. All of them to the kitchen."),
]

def connector_call(path, payload):
    """Call external API through Sprites connector gateway; demo fallback."""
    if not GATEWAY:
        return {"demo": True, "note": "GATEWAY_URL belum diset — mode demo, tanpa key di Sprite."}
    req = urllib.request.Request(GATEWAY + path,
                                 headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())

PAGE = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>BUJANG — Agent Pribadi Norak</title>
<style>body{font-family:Comic Sans MS,cursive;background:repeating-linear-gradient(45deg,#0a0 0 40px,#c00 40px 80px);color:#ff0;text-align:center}
.card{background:#000c;border:5px dashed gold;border-radius:30px;margin:16px auto;padding:16px;max-width:640px}
button{background:hotpink;color:#fff;font-size:20px;border-radius:99px;padding:10px 22px;cursor:pointer}
.blink{animation:b 1s infinite}@keyframes b{50%{opacity:.2}}
.marquee{overflow:hidden;white-space:nowrap}.marquee span{display:inline-block;animation:m 12s linear infinite}
@keyframes m{from{transform:translateX(100%)}to{transform:translateX(-100%)}}
svg{background:#87ceeb;border-radius:20px}</style></head><body>
<h1>🎄 BUJANG 🎄</h1><p class="blink">★ PERSONAL AGENT INDONESIA ★ BOUNTY HUNTER ★ PEMBUAT KONTEN ★</p>
<div class="marquee"><span>Gass mode mandiri • Ranked-only $0 jangan dibangun • Stop dulu = berhenti total •</span></div>
<div class="card"><h2>🏆 Papan Bounty</h2><div id="bounty">memuat…</div>
<button onclick="loadBounty()">Cek Bounty</button></div>
<div class="card"><h2>😂 Cerita Lucu X (ID+EN, ≤280)</h2><p id="story"></p>
<button onclick="loadStory()">Cerita Baru</button></div>
<div class="card"><h2>🕺 Stickman Scroll HP</h2>
<svg width="270" height="480" viewBox="0 0 270 480">
<circle cx="135" cy="110" r="55" fill="none" stroke="#000" stroke-width="10"/>
<circle cx="115" cy="100" r="7"/><circle cx="155" cy="100" r="7"/>
<path d="M110 135 Q135 155 160 135" stroke="#000" stroke-width="8" fill="none"/>
<line x1="135" y1="165" x2="135" y2="300" stroke="#000" stroke-width="12"/>
<line x1="135" y1="210" x2="205" y2="270" stroke="#000" stroke-width="10"/>
<line x1="135" y1="300" x2="90" y2="430" stroke="#000" stroke-width="12"/>
<line x1="135" y1="300" x2="185" y2="430" stroke="#000" stroke-width="12"/>
<rect x="185" y="215" width="70" height="130" rx="12" fill="#111"/>
<rect x="193" y="230" width="54" height="95" fill="#0ff">
<animate attributeName="fill" values="#0ff;#f0f;#ff0;#0ff" dur="2s" repeatCount="indefinite"/></rect>
<text x="135" y="40" font-size="26" text-anchor="middle" font-weight="bold">SATU SCROLL LAGI…</text>
<text x="135" y="470" font-size="20" text-anchor="middle">(bohong.)</text></svg></div>
<p>Dibangun di Sprite Fly.io • Connector: key tidak pernah masuk Sprite • Medan, Sumatera Utara 🇮🇩</p>
<script>
async function loadBounty(){const d=await(await fetch('/api/bounty')).json();
document.getElementById('bounty').innerHTML=d.map(x=>`<p><b>${x.name}</b> — ${x.prize}, deadline ${x.deadline}, fee ${x.fee} → <b>${x.verdict}</b></p>`).join('')}
async function loadStory(){const d=await(await fetch('/api/story')).json();
document.getElementById('story').innerHTML=`🇮🇩 ${d.id}<br>🇬🇧 ${d.en}`}
loadBounty();loadStory();
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/bounty":
            body, ct = json.dumps(BOUNTIES).encode(), "application/json"
        elif self.path == "/api/story":
            s = random.choice(STORIES)
            body, ct = json.dumps({"id": s[0], "en": s[1]}).encode(), "application/json"
        elif self.path == "/api/connector":
            u = connector_call("/user", {})
            body, ct = json.dumps({"connector": "github", "user": u.get("login"),
                                   "repos": u.get("public_repos")}).encode(), "application/json"
        else:
            body, ct = PAGE.encode(), "text/html; charset=utf-8"
        self.send_response(200); self.send_header("Content-Type", ct)
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8080"))), H).serve_forever()
