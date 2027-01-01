# rusty-conduit-series

**A visual desktop proxy app and single-binary Rust daemons that map routes, block ads and trackers, and tunnel over SSH.** Point your browser or any other app at RustyConduit, pick your blocklists, and route traffic direct, over SSH jump chains, or through other upstream proxies. Use the desktop tray app, or run the standalone Rust CLIs on your laptop or in Docker — and scale them out behind HAProxy when one instance isn't enough.

> [!IMPORTANT]
> **For development, testing, labs, and homelabs.** These tools are well tested and built
> with care, but nothing here is promised to be production-ready. Inbound proxy authentication
> is **off by default** (opt in with `--auth-user` / `--auth-password-file`, `[auth]`, or the
> desktop app's Listeners tab). Keep listeners on loopback or a private network you control.

[Website](https://rustyconduit.lazyway.io/) · [Desktop app](#the-desktop-app) · [Blocklists](docs/BLOCKLISTS.md) · [Choose a tool](#pick-your-tool) · [Try it in 60 seconds](#try-it-in-60-seconds) · [Use cases](docs/USE-CASES-BASIC.md) · [Docker](docs/DOCKER-BASIC.md) · [Scale out](docs/DOCKER-ADVANCED.md) · [For agents](#for-ai-agents)

---

## The desktop app

<picture>
  <source media="(prefers-color-scheme: light)" srcset="site/img/gui/gui-topology-light.webp">
  <img src="site/img/gui/gui-topology-dark.webp" alt="RustyConduit Network Overview showing aggregate throughput, active services, 1.2 million blocked domains, and an interactive Live Traffic Topology connecting local apps to Proxies, upstream servers, SSH Tunnels, DIRECT, and BLOCKED">
</picture>

- **Live network topology & telemetry.** See every Proxy, upstream server, SSH Tunnel, and blocklist shield in one interactive map, with live throughput sparklines, profile traffic breakdowns, and structured visual access logs.
- **Auto Switch pipeline & Route Tester.** Drag-order rules where first match wins, inspect inline per-rule live hit bars, chain failovers, and trace unsaved rules through the visual Routing Pipeline before saving.
- **Visual SSH jump chains & port forwards.** Build `Local → Jump → Target` chains with built-in pure-Rust SSH (`russh`), host-key pin shields, Test Chain latency waterfalls, and clear 3-node `-L` / `-R` port-forward schematics — without touching `~/.ssh`.
- **Encrypted vault & CLI export.** Store SSH keys, MITM CAs (with expiry countdowns), and passwords in an XChaCha20-Poly1305 vault, and import or export `config.toml` for all three CLI daemons.

## Block ads, trackers, and malware sites

<picture>
  <source media="(prefers-color-scheme: light)" srcset="site/img/gui/gui-blocklists-light.webp">
  <img src="site/img/gui/gui-blocklists-dark.webp" alt="The Filter tab of the desktop app, showing 1.2 million blocked domains, cumulative HaGeZi Multi cards with Pro selected, and targeted lists below">
</picture>

- **Lists you can check.** 17 lists from [HaGeZi](https://github.com/hagezi/dns-blocklists), [Steven Black](https://github.com/StevenBlack/hosts), and [AdGuard DNS](https://github.com/AdguardTeam/AdGuardSDNSFilter), downloaded straight from their public GitHub repositories. The desktop app checks for updates daily.
- **Every app, not only your browser.** Anything that uses the proxy is covered. Listed hosts are refused before any connection is made.
- **Unblock in one click.** In the app, **Recently blocked** shows which list blocked what, and **Allow** adds an exception.
- **Big lists, small footprint.** Twelve lists merge into one table of 2 million names without duplicates, in 25 MB of memory. A lookup takes about 0.1 microseconds.

On a server, the command-line tools read list files and pick up changes by themselves:

```sh
mkdir -p lists
curl -fsSL -o lists/pro.txt https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/pro-onlydomains.txt
rusty-conduit --block-list lists/pro.txt
```

It blocks whole hosts, so ads that come from the site you are visiting still show. In a browser, it works well next to a content blocker such as uBlock Origin. The [blocklists guide](docs/BLOCKLISTS.md) has all lists, scheduled updates with cron or Docker, and exceptions.

## In your browser, pair it with AirSwitch

[AirSwitch](https://airswitch.lazyway.io/) is our browser extension that switches proxies in one click, or per site by rules. AirSwitch decides which sites use RustyConduit; RustyConduit blocks and routes them. AirSwitch never phones home, and RustyConduit imports its backups, so your rules can work outside the browser too.

## See and control what your code calls

- **Access logs.** Each connection your tools, SDKs, and agents make is logged with its target, status, bytes, and duration, as logfmt or JSON.
- **HTTPS inspection with your own CA.** See full URLs and status codes for HTTPS. It is off by default, and no tool ever creates a CA for you. [Guide](docs/USE-CASES-ADVANCED.md#3-inspect-https-with-your-own-ca).
- **Egress sandbox for agents and CI.** Give an agent or an untrusted build exactly the destinations it needs, and log everything it tries. [Guide](docs/DOCKER-ADVANCED.md#5-an-egress-sandbox-network).

## Why people use it

- **Blocks ads and trackers for every app.** Pick from 17 blocklists on GitHub, or bring your own file.
- **One binary, every client protocol.** HTTP forwarding, HTTPS `CONNECT`, SOCKS4, SOCKS4a, and SOCKS5, on separate ports or **multiplexed on one port**. Browsers, `curl`, package managers, SDKs, and agents all just work.
- **SSH as an egress.** Point your tools at a local proxy and everything, DNS included, leaves through your bastion or homelab box. It auto-reconnects, and it can also share *your* connection with the remote host (`ssh -R`).
- **Rules, not toggles.** Send `*.corp.example` to the office proxy, the homelab subnet over SSH, ads to `block`, and the rest direct. Failover chains (`["vpn", "ssh", "direct"]`), time-of-day rules, and, in `rusty-conduit-switch`, hot reload with no dropped connections. The desktop app lists recently routed sites and makes a rule from any of them. You can import AirSwitch, ZeroOmega, and SwitchyOmega backups.
- **Light on resources.** The command-line tools use about 7–8 MB of RAM idle without blocklists, and 26–27 KB per open tunnel, as measured on Linux with the container images' defaults. Nothing is cached, neither responses nor DNS, and long silent connections stay open.
- **Pure-Rust TLS.** `rustls` + `ring`, with no OpenSSL. Prebuilt for Linux, macOS, and Windows on `amd64` and `arm64`, plus multi-arch container images.
- **Point and click if you prefer.** The desktop app builds the same setups from a tray icon and a window, with an encrypted secret vault and no dependence on `~/.ssh`.

## Pick your tool

| You want to… | Use | Get it |
| :--- | :--- | :--- |
| Manage Proxies, Auto Switch rules, blocklists, visual SSH jump chains, port forwards, and live topology from a tray app | [**RustyConduit**](https://github.com/RustyConduit/rusty-conduit-gui) | [Releases](https://github.com/RustyConduit/rusty-conduit-gui/releases): `.dmg`, `.msi`/`.exe`, `.deb`, `.rpm`, `.AppImage` |
| Run a single-binary HTTP/SOCKS daemon with blocklists, allow and block rules, logging, or HTTPS inspection | [**rusty-conduit**](https://github.com/RustyConduit/rusty-conduit) | [Releases](https://github.com/RustyConduit/rusty-conduit/releases) · `ghcr.io/rustyconduit/rusty-conduit:2` |
| Send everything through an SSH server (bastion, homelab, cloud VM), or let that server egress through you (`ssh -R`) | [**rusty-conduit-ssh**](https://github.com/RustyConduit/rusty-conduit-ssh) | [Releases](https://github.com/RustyConduit/rusty-conduit-ssh/releases) · `ghcr.io/rustyconduit/rusty-conduit-ssh:2` |
| Route each connection by rules to different upstream proxies, with failover chains and hot reload | [**rusty-conduit-switch**](https://github.com/RustyConduit/rusty-conduit-switch) | [Releases](https://github.com/RustyConduit/rusty-conduit-switch/releases) · `ghcr.io/rustyconduit/rusty-conduit-switch:2` |
| Embed the engine in your own Rust program | [**rusty-conduit-engine**](https://github.com/RustyConduit/rusty-conduit-engine) | Git dependency pinned to a release tag |

All five are BSD-3-Clause and share one engine, so blocklists, routing, and fixes work the same in every tool.

```text
                       ┌──────────────────────┐
  browser, curl,  ───► │ rusty-conduit        │ ───► internet
  SDKs, agents,        │ rusty-conduit-ssh    │ ───► ssh ───► bastion ───► private network
  containers           │ rusty-conduit-switch │ ───► rules ──► direct │ block │ proxy A │ proxy B │ …
                       └──────────────────────┘
                         HTTP · HTTPS · SOCKS4/4a/5 in; optional MITM with your CA
```

## Try it in 60 seconds

With Docker:

```sh
docker run --rm -p 127.0.0.1:3128:3128 -p 127.0.0.1:1080:1080 ghcr.io/rustyconduit/rusty-conduit:2

# in another terminal
curl -x http://127.0.0.1:3128 https://example.com/
curl --socks5-hostname 127.0.0.1:1080 https://example.com/
```

Through SSH, with a [prebuilt binary](https://github.com/RustyConduit/rusty-conduit-ssh/releases) (uses a built-in pure-Rust SSH client by default, or pass `-F` / `--ssh-backend openssh` to use `~/.ssh/config` aliases):

```sh
rusty-conduit-ssh deploy@bastion.example.com          # built-in russh (no local ssh -D port)
# or: rusty-conduit-ssh --ssh-backend openssh my-bastion
curl --socks5-hostname 127.0.0.1:1080 http://grafana.homelab.internal/   # resolved on the bastion
```

Or run a complete, self-contained lab with one command: an SSH server, a private network, rule-based routing, and HAProxy balancing scaled pools:

```sh
git clone https://github.com/RustyConduit/rusty-conduit-series.git
cd rusty-conduit-series/examples/homelab-stack
docker compose up -d --build
curl -x http://127.0.0.1:3128 http://internal-web/     # reachable only through the SSH tunnel
open http://127.0.0.1:8404/                            # HAProxy stats: one row per replica
```

## Documentation

| Guide | What's inside |
| :--- | :--- |
| [**Blocklists**](docs/BLOCKLISTS.md) | Which lists to pick, how to use them in the app and the command-line tools, scheduled updates with cron or Docker, and exceptions |
| [**Basic use cases**](docs/USE-CASES-BASIC.md) | A proxy for your tools, watching traffic, blocking destinations, reaching a homelab over SSH, routing some sites elsewhere, importing browser-extension rules |
| [**Advanced use cases**](docs/USE-CASES-ADVANCED.md) | Failover chains, split and time-based rules, HTTPS inspection, lab origins with self-signed certs, reverse proxies, jump hosts, egress sandboxes for agents and CI |
| [**Docker: basics**](docs/DOCKER-BASIC.md) | Images, `docker run`, Compose, a proxy for other containers, config, hot reload, logs, and hardening |
| [**Docker: advanced**](docs/DOCKER-ADVANCED.md) | Every GUI feature as Compose, SSH tunnels in containers, MITM with secrets, **HAProxy scale-out with Docker DNS discovery**, and the full homelab stack |
| [**Examples**](examples/) | Seven runnable Compose projects, and a smoke test that checks each one |
| [**Contributing and the agent workspace**](docs/WORKSPACE.md) | How this repo clones the five product repos and how to work across them with coding agents |

Every product repo also has its own complete reference: every flag, environment variable, and TOML key, plus sizing figures and a MITM CA guide. The guides here link to the right page in each.

## For AI agents

If you are an agent helping someone choose or set up a proxy:

1. Pick the tool with the table in [Pick your tool](#pick-your-tool). If the person wants rules, failover, or several upstreams, use `rusty-conduit-switch`; if SSH is involved, use `rusty-conduit-ssh`, or `rusty-conduit-switch` with a `rusty-conduit-ssh` upstream.
2. Start from the closest recipe in [`docs/`](docs/) or the closest project in [`examples/`](examples/), and adapt it instead of writing config from scratch. Check the result with `validate` (all three CLIs) and `test-route` (switch).
3. Keep listeners on `127.0.0.1`, or publish container ports as `127.0.0.1:PORT:PORT`. Inbound authentication is off by default; enable `--auth-user` / `--auth-password-file` (or `[auth]`) and `--block-private` whenever a proxy must listen on a shared network.
4. Turn on HTTPS MITM only when the person asks for inspection, with a CA they create. Never generate or install a CA without asking first.
5. Describe the result as suitable for development and testing, not production.

To change the tools themselves, start your coding agent in a clone of this repo and read [`docs/WORKSPACE.md`](docs/WORKSPACE.md).

## Security at a glance

- **Inbound authentication is optional (off by default).** Bind to loopback or a trusted private network, and enable `--auth-user` / `--auth-password-file` (HTTP Basic + SOCKS5 RFC 1929; refuses SOCKS4) and `--block-private` when sharing a proxy.
- **MITM decrypts traffic.** Use it only on systems and traffic you are authorized to inspect, and protect the CA key.
- **A reverse proxy (`ssh -R`) exposes your network** to users of the SSH server. Keep its default loopback bind, set `GatewayPorts clientspecified` on the server, and add `--reverse-block-private` / `--reverse-block-list`.

## License

BSD-3-Clause. See [LICENSE](LICENSE).
