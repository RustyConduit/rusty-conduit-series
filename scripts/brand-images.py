#!/usr/bin/env python3
"""Render the GitHub org avatar and one social preview card per repo as PNGs.

Usage: python3 scripts/brand-images.py OUT_DIR

Writes OUT_DIR/org-avatar.png (1024x1024) and OUT_DIR/social-<repo>.png (1280x640),
drawn from site/logo.svg in the site's dark palette. GitHub has no API for org avatars or
social previews, so upload them by hand: org Settings > Profile picture, and each repo's
Settings > Social preview. Needs Google Chrome or Chromium; set CHROME to its binary if it is
not at the macOS default path.
"""

import html
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace'
SANS = 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'

# Taglines follow the README tool table; change both together.
# Tuple: (repo, eyebrow, tagline, accent_hex, glow_rgba, pills)
CARDS = [
    (
        "rusty-conduit-series",
        "START HERE · DESKTOP APP & RUST DAEMONS",
        "A visual desktop proxy app and single-binary Rust daemons to map routes, block ads, and tunnel over SSH.",
        "#60a5fa",
        "rgba(59,130,246,.28)",
        ["Desktop Tray App", "17 Blocklists", "SSH & Rules", "BSD-3-Clause"],
    ),
    (
        "rusty-conduit-gui",
        "DESKTOP APP · MACOS · WINDOWS · LINUX",
        "Live traffic topology, Auto Switch pipeline, 17 auto-updating blocklists, visual SSH jump chains, and an encrypted vault.",
        "#2dd4bf",
        "rgba(59,130,246,.30)",
        ["Live Topology", "Auto Switch", "Pure-Rust SSH", "Zero ~/.ssh"],
    ),
    (
        "rusty-conduit",
        "CLI DAEMON · DIRECT PROXY",
        "Single-binary HTTP/HTTPS and SOCKS4/4a/5 proxy with blocklists, allow/block rules, structured logs, and optional MITM.",
        "#60a5fa",
        "rgba(59,130,246,.26)",
        ["HTTP & SOCKS", "Live Blocklists", "~7 MB Idle", "Zero OpenSSL"],
    ),
    (
        "rusty-conduit-ssh",
        "CLI DAEMON · SSH TUNNEL PROXY",
        "Send everything (DNS included) through an SSH bastion or homelab box, or give a remote host egress via ssh -R.",
        "#2dd4bf",
        "rgba(45,212,191,.24)",
        ["Auto-Reconnect", "Remote DNS", "ssh -D & -R", "Jump Chains"],
    ),
    (
        "rusty-conduit-switch",
        "CLI DAEMON · RULE ROUTER",
        "Route each connection by rules to upstream proxies, with failover chains, AirSwitch backup import, and zero-drop hot reload.",
        "#a78bfa",
        "rgba(167,139,250,.24)",
        ["Failover Chains", "Hot Reload", "AirSwitch Import", "test-route CLI"],
    ),
    (
        "rusty-conduit-engine",
        "RUST LIBRARY · SHARED ENGINE",
        "Embed the pure-Rust HTTP/HTTPS, SOCKS, blocklist, routing, and MITM engine behind every RustyConduit tool.",
        "#38bdf8",
        "rgba(56,189,248,.24)",
        ["rustls + ring", "0.1 µs Blocklist", "Rule Engine", "BSD-3-Clause"],
    ),
]

# Full-bleed Option A ("Precision Conduit Node") for GitHub's org avatar
# (works cleanly under both GitHub's rounded-square and circular crops).
AVATAR = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;width:1024px;height:1024px;overflow:hidden;background:#1d4ed8}
svg{display:block}
</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 64 64" fill="none">
  <defs>
    <linearGradient id="av-bg" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#3b82f6"/>
      <stop offset="100%" stop-color="#1d4ed8"/>
    </linearGradient>
    <linearGradient id="av-shine" x1="32" y1="0" x2="32" y2="34" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="av-glow" cx="32" cy="32" r="20" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#2dd4bf" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#2dd4bf" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="64" height="64" fill="url(#av-bg)"/>
  <rect width="64" height="64" fill="url(#av-shine)"/>
  <circle cx="32" cy="32" r="20" fill="url(#av-glow)"/>
  <path d="M10.5 32h10.5" stroke="#ffffff" stroke-width="5.4" stroke-linecap="round"/>
  <path d="M43 32h10.5" stroke="#93c5fd" stroke-width="5.4" stroke-linecap="round"/>
  <circle cx="32" cy="32" r="11" stroke="#ffffff" stroke-width="5.4"/>
  <path d="M29.8 27l6.2 5-6.2 5" stroke="#2dd4bf" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg></body></html>"""

CARD = """<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}
html,body{{margin:0;width:1280px;height:640px;overflow:hidden}}
body{{
  position:relative;
  background-color:#070b12;
  background-image:
    radial-gradient(540px 420px at 200px 285px, {glow}, transparent 72%),
    radial-gradient(480px 360px at 1120px 110px, rgba(45,212,191,.13), transparent 72%),
    radial-gradient(circle at 1px 1px, rgba(148,163,184,.14) 1px, transparent 0);
  background-size:100% 100%, 100% 100%, 32px 32px;
  color:#e6ebf4;
  font-family:{sans};
  -webkit-font-smoothing:antialiased;
}}
.top-bar{{
  position:absolute;top:0;left:0;right:0;height:6px;
  background:linear-gradient(90deg, #3b82f6 0%, {accent} 55%, #2dd4bf 100%);
}}
.conduit-rail{{
  position:absolute;left:0;right:0;top:284px;height:2px;
  background:linear-gradient(90deg, transparent 0%, rgba(147,197,253,.28) 12%, rgba(45,212,191,.22) 32%, transparent 65%);
}}
.main{{
  position:absolute;inset:56px 72px 104px 72px;
  display:flex;align-items:center;gap:56px;
}}
.logo-wrap{{
  flex:none;width:216px;height:216px;
  filter:drop-shadow(0 24px 44px rgba(0,0,0,.55)) drop-shadow(0 0 28px {glow});
}}
.logo-wrap svg{{width:216px;height:216px;display:block}}
.copy{{flex:1;min-width:0;display:flex;flex-direction:column;gap:16px}}
.eyebrow{{
  display:inline-flex;align-items:center;gap:10px;align-self:flex-start;
  font:700 18px/1.2 {mono};letter-spacing:0.12em;
  color:{accent};margin:0;
}}
.eyebrow .dot{{
  width:9px;height:9px;border-radius:50%;background:{accent};
  box-shadow:0 0 12px {accent};
}}
.name{{
  font:800 58px/1.05 {mono};letter-spacing:-1.5px;margin:0;color:#f8fafc;
}}
.tag{{
  font:400 26px/1.42 {sans};color:#a3b1c6;margin:0;max-width:780px;
}}
.pills{{
  display:flex;flex-wrap:wrap;gap:10px;margin-top:6px;
}}
.pill{{
  font:600 17px/1 {mono};
  padding:9px 15px;border-radius:999px;
  background:rgba(20,28,44,.92);
  border:1px solid rgba(148,163,184,.24);
  color:#cbd5e1;
}}
.pill:first-child{{
  background:rgba(59,130,246,.14);
  border-color:rgba(96,165,250,.38);
  color:{accent};
}}
.foot{{
  position:absolute;left:72px;right:72px;bottom:38px;
  padding-top:20px;border-top:1px solid rgba(148,163,184,.18);
  display:flex;justify-content:space-between;align-items:center;
  font:500 21px/1 {mono};color:#8c9bb3;
}}
.foot .site{{color:#60a5fa;font-weight:600}}
</style></head><body>
<div class="top-bar"></div>
<div class="conduit-rail"></div>
<div class="main">
  <div class="logo-wrap">{logo}</div>
  <div class="copy">
    <p class="eyebrow"><span class="dot"></span>{eyebrow}</p>
    <p class="name">{name}</p>
    <p class="tag">{tag}</p>
    <div class="pills">{pills}</div>
  </div>
</div>
<div class="foot"><span>github.com/RustyConduit/{name}</span><span class="site">rustyconduit.lazyway.io</span></div>
</body></html>"""


def shot(page: pathlib.Path, png: pathlib.Path, width: int, height: int) -> None:
    subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--force-device-scale-factor=1", f"--window-size={width},{height}",
         f"--screenshot={png}", page.as_uri()],
        check=True, capture_output=True,
    )


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: brand-images.py OUT_DIR")
    out = pathlib.Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    logo = (ROOT / "site" / "logo.svg").read_text().strip()
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp)
        page = work / "avatar.html"
        page.write_text(AVATAR)
        shot(page, out / "org-avatar.png", 1024, 1024)
        for name, eyebrow, tag, accent, glow, pills in CARDS:
            pill_html = "".join(f'<span class="pill">{html.escape(p)}</span>' for p in pills)
            page = work / f"{name}.html"
            page.write_text(CARD.format(
                sans=SANS, mono=MONO, logo=logo,
                eyebrow=html.escape(eyebrow), name=html.escape(name), tag=html.escape(tag),
                accent=accent, glow=glow, pills=pill_html,
            ))
            shot(page, out / f"social-{name}.png", 1280, 640)
    for png in sorted(out.glob("*.png")):
        print(png)


if __name__ == "__main__":
    main()
