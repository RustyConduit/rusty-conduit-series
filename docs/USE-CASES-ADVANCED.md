# Advanced use cases

Recipes that combine features: failover, rule tables, HTTPS inspection, reverse proxies, jump hosts, and egress sandboxes. They assume you have read the [basic use cases](USE-CASES-BASIC.md).

- Back to [README](../README.md) · [Basic use cases](USE-CASES-BASIC.md) · [Docker: advanced](DOCKER-ADVANCED.md)

> For development, testing, and homelabs, never as a promise of production readiness. Inbound authentication is off by default (opt in with `--auth-user` / `--auth-password-file` or `[auth]`), and HTTPS inspection decrypts traffic: use it only where you are allowed to.

Full references, one per product:

| Product | Reference |
| :--- | :--- |
| `rusty-conduit` | [Advanced User Guide](https://github.com/RustyConduit/rusty-conduit/blob/main/docs/USER-GUIDE-ADVANCED.md) · [MITM CA Guide](https://github.com/RustyConduit/rusty-conduit/blob/main/docs/MITM-CA-GUIDE.md) · [Sizing](https://github.com/RustyConduit/rusty-conduit/blob/main/docs/PERFORMANCE-AND-SIZING.md) |
| `rusty-conduit-ssh` | [Advanced User Guide](https://github.com/RustyConduit/rusty-conduit-ssh/blob/main/docs/USER-GUIDE-ADVANCED.md) · [MITM CA Guide](https://github.com/RustyConduit/rusty-conduit-ssh/blob/main/docs/MITM-CA-GUIDE.md) · [Sizing](https://github.com/RustyConduit/rusty-conduit-ssh/blob/main/docs/PERFORMANCE-AND-SIZING.md) |
| `rusty-conduit-switch` | [Advanced User Guide](https://github.com/RustyConduit/rusty-conduit-switch/blob/main/docs/USER-GUIDE-ADVANCED.md) · [MITM CA Guide](https://github.com/RustyConduit/rusty-conduit-switch/blob/main/docs/MITM-CA-GUIDE.md) · [Sizing](https://github.com/RustyConduit/rusty-conduit-switch/blob/main/docs/PERFORMANCE-AND-SIZING.md) |

---

## 1. Failover chains

**Tool:** `rusty-conduit-switch`

Any `target` or `default` can be an ordered list:

```toml
[routing]
default = ["home-proxy", "direct"]

[[routing.rules]]
name = "work"
host_wildcard = ["*.corp.example"]
target = ["vpn", "ssh", "direct"]
```

- Profiles are tried in order, each bounded by `connect_timeout` (default `10s`; lower it so failover is quick).
- The next profile is tried only if the TCP connect or proxy handshake fails. A connection is never retried once bytes have flowed.
- `block` in a chain stops it. Logs show which profile served each connection, and failed attempts appear at `DEBUG`.

To spread load over several identical proxies, rather than fail over between them, put them behind HAProxy: see [Docker: advanced](DOCKER-ADVANCED.md#4-scale-out-with-haproxy-and-docker-dns).

## 2. Rules by protocol, port, time, and URL

**Tool:** `rusty-conduit-switch`

```toml
# Weekday office hours through the office proxy, otherwise direct
[[routing.rules]]
name = "office-hours"
host_wildcard = ["*.saas.example"]
weekday = ["mon-fri"]
time = ["08:30-18:00"]
target = "office"

# SSH and database ports through the bastion's SOCKS port
[[routing.rules]]
name = "admin-ports"
port = [22, 5432, "6379-6380"]
target = "bastion"

# SOCKS clients get their own table; HTTP clients keep the unified [routing] table
[routing.socks]
default = "bastion"
inherit = false
```

- **Every field in a rule must match** (AND); any value within a field may match (OR). Use separate rules for "this host *or* that subnet".
- **`cidr` / `ip` rules** match only IP literals unless you set `resolve_dns = true`, which resolves names locally and so reveals them to your local DNS server.
- **URL rules** (`url_wildcard`, `url_regex`, `keyword`) see URLs only for plain HTTP and for HTTPS decrypted by MITM, never for opaque `CONNECT` tunnels or SOCKS.
- **`composite` profiles** pick a different upstream for `http://`, `https://`, and everything else.

Check any destination before you rely on it:

```sh
rusty-conduit-switch test-route --config config.toml db.corp.example:5432
rusty-conduit-switch test-route --config config.toml --inbound socks api.saas.example:443
```

## 3. Inspect HTTPS with your own CA

**Tool:** any of the three CLIs

MITM is **off by default** and no tool ever creates a CA for you. Create a dedicated one (the [MITM CA Guide](https://github.com/RustyConduit/rusty-conduit/blob/main/docs/MITM-CA-GUIDE.md) has the `openssl` commands, and [Docker: advanced](DOCKER-ADVANCED.md#3-https-inspection-in-containers) has a version that runs in a container), then:

```sh
rusty-conduit --mitm-ca-cert ca.pem --mitm-ca-key ca.key --log-level DEBUG
curl --cacert ca.pem -x http://127.0.0.1:3128 https://example.com/
```

- Access records now show each decrypted request's method, full URL, and status, with `mitm=true`. HTTP/1.1 and HTTP/2 are supported.
- Clients must trust `ca.pem`. Trust it per tool where you can (`curl --cacert`, `NODE_EXTRA_CA_CERTS`, `REQUESTS_CA_BUNDLE`, `SSL_CERT_FILE`) rather than system-wide.
- With switch, MITM also enables URL rules on HTTPS, so requests on one tunnel can go to different upstreams.
- To leave specific pinned or sensitive hosts untouched by MITM, pass `--mitm-bypass-host` (or `[mitm] bypass_hosts = [...]`, using the same exact domain, `*.domain`, IP, or CIDR syntax), or set `bypass_mitm = true` on individual routing rules in `rusty-conduit-switch` / `rusty-conduit-gui`; matching `CONNECT` tunnels pass through opaquely (`mitm=false`).
- `--socks-block-web` refuses HTTP and HTTPS over SOCKS, so web traffic cannot dodge inspection by switching protocols.
- Protect the key: a dedicated CA, `chmod 600`, never in Git or an image. Remove the CA from every trust store when you are done.

## 4. Lab origins with self-signed certificates

**Tool:** any of the three CLIs, with MITM on

Under MITM the proxy verifies every upstream certificate strictly. For a lab whose services use self-signed certificates, skip verification for those hosts only:

```sh
rusty-conduit --mitm-ca-cert ca.pem --mitm-ca-key ca.key \
  --mitm-insecure-host "*.lab.internal,10.20.0.0/16"
```

Every other destination is still verified. `--mitm-insecure` trusts every upstream blindly; it is unsafe and logs a startup warning, so prefer the host list.

## 5. Give a remote machine internet through yours

**Tool:** `rusty-conduit-ssh` reverse proxy (`ssh -R`)

For a VM or box with no egress of its own, publish an HTTP and SOCKS proxy *on the SSH server* whose traffic leaves from your machine:

```sh
rusty-conduit-ssh deploy@build-box --reverse-http-port 8888 --reverse-socks-port 8888 \
  --reverse-block-private --reverse-block-list lists/pro.txt
```

On the remote machine:

```sh
export https_proxy=http://127.0.0.1:8888
curl https://example.com/
```

- Anyone who can reach that port on the server can reach what your machine can reach, so keep `--reverse-bind 127.0.0.1` (the default), `--reverse-block-private` (blocks loopback, RFC 1918, link-local/metadata, CGNAT, and unspecified ranges), and `--reverse-block-list` if you also want domain blocklists on the reverse side. The reverse proxy automatically refuses bounces to its own and the forward proxy's listeners.
- **The SSH server decides the final bind.** With `GatewayPorts yes` in its `sshd_config`, it listens on every interface even when you ask for loopback. Use `GatewayPorts clientspecified`.
- Add `--http-port 0 --socks-port 0` for a reverse-only proxy.

## 6. Jump hosts, built-in `russh`, and port forwards

**Tool:** `rusty-conduit-ssh` (or GUI Tunnels)

By default (`--ssh-backend auto`), `rusty-conduit-ssh` uses its built-in pure-Rust SSH client (`russh`) with strict `known_hosts` verification and **no local `ssh -D` TCP port**, switching to system OpenSSH automatically when you pass OpenSSH-only flags (`-F`, `--ssh-bin`, `--ssh-socks-bind`, `--ssh-socks-port`, or extra args after `--`), or when you request `--ssh-backend openssh`:

```sh
# Built-in pure-Rust SSH (russh) with jump hosts and custom known_hosts
rusty-conduit-ssh -J jump1.example.com,jump2.example.com --ssh-known-hosts ./known_hosts deploy@inner.example.com

# System OpenSSH fallback for ~/.ssh/config aliases or extra ssh arguments after --
rusty-conduit-ssh --ssh-backend openssh my-bastion -- -L 127.0.0.1:5432:db.internal:5432
```

For unattended logins, each jump host that needs a password takes its own file: `--ssh-jump-password-file jump1.example.com=<PATH>`, next to `--ssh-password-file` for the target (restrict password files to `chmod 600`; keyboard-interactive prompts are off by default unless `--ssh-allow-kbd-interactive` is passed). See [Password login without a terminal](https://github.com/RustyConduit/rusty-conduit-ssh/blob/main/docs/USER-GUIDE-ADVANCED.md#password-login-without-a-terminal).

`ProxyJump` in `~/.ssh/config` works with `--ssh-backend openssh` (or `-F`). The GUI builds the same chain visually, hop by hop, with its own SSH engine and host-key store.

## 7. Inbound client sign-in and blocking private networks

**Tool:** any of the three CLIs (or GUI Proxies)

When a proxy listens on a shared host or LAN, require client credentials and block private/internal ranges:

```sh
chmod 600 proxy-password.txt
rusty-conduit --bind 10.0.0.5 \
  --auth-user alice --auth-password-file proxy-password.txt \
  --block-private
```

- **HTTP / HTTPS** clients receive `407 Proxy Authentication Required` (`Basic`) until they present the configured credentials; `Proxy-Authorization` is stripped before forwarding.
- **SOCKS5** clients authenticate with RFC 1929 username/password; **SOCKS4/4a** is automatically refused when authentication is enabled.
- **`--block-private`** blocks loopback, RFC 1918, link-local / cloud metadata (`169.254.0.0/16`), CGNAT, and unspecified ranges (like adding them to `--block`, so `--allow` becomes exceptions to that blocklist). Direct dials also always refuse the proxy's own listeners (runtime self-loop guard).
- Credentials travel in clear text on the client connection (as HTTP Basic and SOCKS5 RFC 1929 define), so still keep the listener on loopback or a trusted private network.

## 8. An egress sandbox for agents, CI, and untrusted builds

**Tool:** `rusty-conduit` with an allowlist

Give an agent or a build exactly the destinations it needs, and log everything it tries:

```sh
rusty-conduit --allow "github.com,*.github.com,*.githubusercontent.com,registry.npmjs.org,pypi.org,files.pythonhosted.org" \
  --log-level DEBUG --log-format json --http-access-log egress.jsonl --socks-log egress-socks.jsonl
```

- Denied destinations get `403` (HTTP) or a SOCKS rejection, logged as `status=403` (HTTP) or `status=not_allowed` (SOCKS).
- An allowlist only helps if the client cannot bypass the proxy. In Docker, put the client on an `internal: true` network whose only way out is the proxy: [Docker: advanced](DOCKER-ADVANCED.md#5-an-egress-sandbox-network).
- **Use `--allow` on its own.** With `--block` also set, `--allow` only carves exceptions out of the blocklist and every other destination is allowed. An allowlist alone already denies cloud metadata (`169.254.169.254`) and your LAN unless you list them.

## 9. Long-lived and silent connections

All three CLIs have no idle timeout on established tunnels and turn on TCP keepalive on both sides (default `60s` idle, then `10s` × `5` probes), so NAT, firewalls, and VPNs keep long polls, streaming responses, and quiet agent sessions open. Tune with `--tcp-keepalive`, `--tcp-keepalive-interval`, and `--tcp-keepalive-retries`. For SSH, `--ssh-server-alive-interval` and `--ssh-server-alive-count-max` detect a dead tunnel. Anything in front of the proxy, such as HAProxy, needs long timeouts too.

## 10. Branded error pages

Replace the built-in HTML for errors the proxy itself returns (`403` from a filter, `407`, `502`, `504`, …):

```sh
rusty-conduit --error-page error.html     # placeholders: {{status}} {{reason}} {{message}} {{target}}
```

Responses from origin servers are never changed.

## 11. Sizing and limits

Each CLI raises its open-file limit at startup and needs about `2 × max_connections + 64` descriptors. Memory is about 7–8 MB idle plus 26–27 KB per open tunnel on Linux with `MALLOC_ARENA_MAX=2`, which the images set. When one instance is not enough, or you want rolling restarts, run several behind HAProxy: [Docker: advanced](DOCKER-ADVANCED.md#4-scale-out-with-haproxy-and-docker-dns). Each product's sizing guide has the measured figures.
