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
CARDS = [
    ("rusty-conduit-series", "start here",
     "Small, fast HTTP/HTTPS and SOCKS proxies in Rust: direct, over SSH, or by rules, plus a desktop app."),
    ("rusty-conduit", "proxy CLI",
     "A local HTTP/SOCKS proxy, with logging, allow/block lists, or HTTPS inspection."),
    ("rusty-conduit-ssh", "SSH tunnel proxy",
     "Send everything through an SSH server, or let that server egress through you."),
    ("rusty-conduit-switch", "rule-based switch",
     "Route each connection by rules to different upstream proxies, with failover and hot reload."),
    ("rusty-conduit-gui", "desktop app",
     "Run them all from a tray app, with saved Proxies and SSH Tunnels. macOS, Windows, Linux."),
    ("rusty-conduit-engine", "Rust library",
     "The shared proxy, routing, and MITM engine behind every rusty-conduit tool."),
]

AVATAR = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;width:1024px;height:1024px;overflow:hidden;background:#2563eb}
svg{display:block}
</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
<rect width="1024" height="1024" fill="#2563eb"/>
<rect x="0" y="464" width="1024" height="96" fill="#fff"/>
<circle cx="512" cy="512" r="200" fill="none" stroke="#fff" stroke-width="96"/>
</svg></body></html>"""

CARD = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:1280px;height:640px;overflow:hidden}}
body{{position:relative;background:#0b0f17;
  background-image:radial-gradient(circle at 212px 320px, rgba(37,99,235,.28), rgba(11,15,23,0) 420px);
  color:#e5e9f0;font-family:{sans}}}
.pipe{{position:absolute;left:212px;right:0;top:316px;height:8px;
  background:linear-gradient(90deg,#2563eb 0%,rgba(37,99,235,.55) 35%,rgba(37,99,235,0) 100%)}}
.logo{{position:absolute;left:92px;top:200px;width:240px;height:240px}}
.logo svg{{width:240px;height:240px;display:block}}
.top{{position:absolute;left:392px;right:72px;bottom:352px}}
.eyebrow{{font:600 26px/1.2 {mono};color:#60a5fa;margin:0 0 10px}}
.name{{font:700 64px/1.05 {mono};letter-spacing:-1px;margin:0}}
.tag{{position:absolute;left:392px;right:96px;top:352px;font:400 31px/1.4 {sans};color:#9aa5b8;margin:0}}
.foot{{position:absolute;left:72px;right:72px;bottom:44px;display:flex;justify-content:space-between;
  font:500 22px/1 {mono};color:#9aa5b8}}
.foot .site{{color:#60a5fa}}
</style></head><body>
<div class="pipe"></div>
<div class="logo">{logo}</div>
<div class="top"><p class="eyebrow">{eyebrow}</p><p class="name">{name}</p></div>
<p class="tag">{tag}</p>
<div class="foot"><span>github.com/rusty-conduit/{name}</span><span class="site">rusty-conduit.lazyway.io</span></div>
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
        for name, eyebrow, tag in CARDS:
            page = work / f"{name}.html"
            page.write_text(CARD.format(sans=SANS, mono=MONO, logo=logo, eyebrow=html.escape(eyebrow),
                                        name=html.escape(name), tag=html.escape(tag)))
            shot(page, out / f"social-{name}.png", 1280, 640)
    for png in sorted(out.glob("*.png")):
        print(png)


if __name__ == "__main__":
    main()
