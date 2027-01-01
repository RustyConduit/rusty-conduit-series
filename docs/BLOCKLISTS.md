# Blocklists

Block ads, trackers, malware, and other unwanted sites for every app that uses the proxy. You pick public blocklists; RustyConduit refuses the hosts on them before any connection is made.

- Back to [README](../README.md) · [Basic use cases](USE-CASES-BASIC.md) · [Docker: basics](DOCKER-BASIC.md)

> For development, testing, and homelabs. Inbound authentication is off by default (`--auth-user` / `--auth-password-file` enables it): keep listeners on `127.0.0.1` (the default) or a private network you control.

---

## 1. In the desktop app

1. Open a Proxy and go to its **Filter** tab.
2. Under **Blocklists**, pick one HaGeZi Multi list, and tick any others you want.
3. Press **Save**.

The [desktop app](https://github.com/RustyConduit/rusty-conduit-gui) downloads the lists you picked and checks for new versions daily while it runs. **Recently blocked** on the same tab shows which list blocked what. If a site breaks, press **Allow** next to it.

Until a newly picked list has been downloaded, it blocks nothing.

## 2. With the command-line tools

`rusty-conduit`, `rusty-conduit-ssh`, and `rusty-conduit-switch` read list files. They never download anything themselves.

```sh
mkdir -p lists
curl -fsSL -o lists/pro.txt https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/pro-onlydomains.txt

rusty-conduit --block-list lists/pro.txt
```

In another terminal:

```sh
curl -I -x http://127.0.0.1:3128 http://google-analytics.com/     # HTTP/1.1 403 Forbidden
```

Use several files by repeating the flag, separating them with commas, or in `config.toml`:

```toml
block_lists = ["/etc/lists/pro.txt", "/etc/lists/tif.txt"]
allow = ["example.com", "*.example.com"]     # exceptions
```

- **Formats:** plain domain lists, hosts files, and AdGuard DNS filter lists. A name in a domain list or an AdGuard rule also blocks its subdomains; a hosts file, such as Steven Black's, blocks only the exact names it lists. Lines the tool cannot use are skipped and counted in the log.
- **Updates:** the tools look at the files every 60 seconds and load the ones that changed. No restart, and open connections stay open. `rusty-conduit-switch` also looks at once when it gets `SIGHUP`.
- **Missing or broken files** stop startup by default so a mistyped path does not quietly block nothing (pass `--allow-missing-block-list` for cron-first setups where files arrive after startup; `--allow` then stays an allowlist until every list loads). Once running, a list that goes bad keeps its last good entries. `validate` reports bad files as errors.
- **`rusty-conduit-ssh`** applies `--block-list` to its forward proxy and `--reverse-block-list` to its reverse proxy.
- **`rusty-conduit-switch`** checks the lists before its routing rules. `test-route` shows which list blocks a host.

> [!WARNING]
> `--allow` changes its meaning next to a blocklist. On its own, it is an allowlist: only those destinations work. Together with `--block-list` or `--block`, its entries are only exceptions, and every other destination is allowed. Only host names work as exceptions to a list, not IP addresses or CIDRs.

## 3. Which lists

These are the lists the desktop app offers, all on GitHub. Start with **Pro** alone; add more when you need them.

| List | Blocks | Name in the update script |
| :--- | :--- | :--- |
| [HaGeZi Light](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/light-onlydomains.txt) | Ads and trackers, relaxed | `light` |
| [HaGeZi Normal](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/multi-onlydomains.txt) | Relaxed to balanced | `multi` |
| [HaGeZi Pro](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/pro-onlydomains.txt) | Balanced | `pro` |
| [HaGeZi Pro++](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/pro.plus-onlydomains.txt) | Balanced to aggressive | `pro.plus` |
| [HaGeZi Ultimate](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/ultimate-onlydomains.txt) | Aggressive; may break sites | `ultimate` |
| [HaGeZi Threat Intelligence Feeds](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/tif-onlydomains.txt) | Malware, phishing, and scams; large | `tif` |
| [HaGeZi Fake](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/fake-onlydomains.txt) | Fake shops and rip-offs | `fake` |
| [HaGeZi Pop-Up Ads](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/popupads-onlydomains.txt) | Annoying and malicious pop-ups | `popupads` |
| [HaGeZi DoH/VPN/Tor/Proxy Bypass](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/doh-vpn-proxy-bypass-onlydomains.txt) | Encrypted DNS, VPN, Tor, and proxy services, Tailscale included | `doh-vpn-proxy-bypass` |
| [HaGeZi Safesearch not supported](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/nosafesearch-onlydomains.txt) | Search engines without Safesearch | `nosafesearch` |
| [HaGeZi Dynamic DNS](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/dyndns-onlydomains.txt) | Dynamic DNS services | `dyndns` |
| [HaGeZi Badware Hoster](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/hoster-onlydomains.txt) | Free hosting often used for malware | `hoster` |
| [HaGeZi Anti Piracy](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/anti.piracy-onlydomains.txt) | Piracy sites | `anti.piracy` |
| [HaGeZi Gambling](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/gambling-onlydomains.txt) | Gambling sites; large | `gambling` |
| [HaGeZi Social Networks](https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/social-onlydomains.txt) | Facebook, Reddit, X, and others | `social` |
| [Steven Black hosts](https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts) | Ads and malware; exact names only | `stevenblack` |
| [AdGuard DNS filter](https://raw.githubusercontent.com/AdguardTeam/AdGuardSDNSFilter/gh-pages/Filters/filter.txt) | Ads and trackers | `adguard` |

The five Multi lists, Light to Ultimate, build on each other: one is enough.

The lists belong to their authors, and RustyConduit ships none of them: [HaGeZi](https://github.com/hagezi/dns-blocklists) (GPL-3.0), [Steven Black](https://github.com/StevenBlack/hosts) (MIT), [AdGuard](https://github.com/AdguardTeam/AdGuardSDNSFilter) (GPL-3.0). Report a wrongly blocked site to the list's project.

## 4. Keep the files fresh

[`update-blocklists.sh`](../examples/blocklists/update-blocklists.sh) downloads lists by the names in the table above. It checks each download and replaces a file only with a good one, so a failed download keeps the old copy. It needs a POSIX shell and `curl`.

```sh
curl -fsSLO https://raw.githubusercontent.com/RustyConduit/rusty-conduit-series/main/examples/blocklists/update-blocklists.sh
chmod +x update-blocklists.sh
./update-blocklists.sh ~/lists pro tif
```

### With cron

Run `crontab -e` and add one line, with your own paths and a minute of your choice:

```text
17 4 * * * "$HOME/update-blocklists.sh" "$HOME/lists" pro tif
```

Once a day is enough. The proxy picks up the new files by itself.

### With Docker

[`examples/blocklists`](../examples/blocklists/compose.yaml) is a complete project: the proxy, and a small container that updates the lists daily.

```sh
git clone https://github.com/RustyConduit/rusty-conduit-series.git
cd rusty-conduit-series/examples/blocklists
docker compose up -d --wait
curl -I -x http://127.0.0.1:3128 http://google-analytics.com/     # 403
```

In your own setup, mount the **folder** with the lists, not single files. An update replaces the files, and a container that has a single file mounted keeps seeing the old one.

## 5. What is not blocked

- **Ads from the site itself.** The lists hold host names, so ads and trackers served from the site you are visiting still load. In a browser, a content blocker such as uBlock Origin covers those; the two work well together.
- **Apps that don't use the proxy.** To choose per site what goes through the proxy in your browser, use [AirSwitch](https://airswitch.lazyway.io/).
- **Apps that look up names themselves** and send the proxy an IP address. For SOCKS, use `socks5h://` (or `curl --socks5-hostname`), so that the proxy gets the name.
- **Connections that were already open** when a list changed.

## 6. Size and speed

All lists merge into one table without duplicates. Ten HaGeZi lists plus Steven Black and AdGuard hold 2,055,437 different names in 24.7 MB of memory, and a lookup takes about 0.1 microseconds (measured with the engine's benchmark on an Apple Silicon Mac). At most 32 files can be used at once.
