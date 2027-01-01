#!/bin/sh
# Download blocklists from GitHub into a folder. A list that cannot be
# downloaded, or that does not look like the expected list, keeps its old copy.
#
# Usage: update-blocklists.sh <folder> <list>...
#
#   stevenblack   Steven Black's unified hosts file
#   adguard       AdGuard DNS filter
#   any other     a HaGeZi list: light, multi, pro, pro.plus, ultimate, tif,
#                 fake, popupads, doh-vpn-proxy-bypass, nosafesearch, dyndns,
#                 hoster, anti.piracy, gambling, social
if [ $# -lt 2 ]; then
  echo "usage: $0 <folder> <list>..." >&2
  exit 2
fi
dir=$1
shift
raw=https://raw.githubusercontent.com
mkdir -p "$dir" || exit 1
rc=0
for name in "$@"; do
  case $name in
    stevenblack)
      url=$raw/StevenBlack/hosts/master/hosts
      header='^# Title: StevenBlack/hosts' ;;
    adguard)
      url=$raw/AdguardTeam/AdGuardSDNSFilter/gh-pages/Filters/filter.txt
      header='^! Title: AdGuard DNS filter' ;;
    *[!a-z.-]* | .* | '')
      echo "not a list name: $name" >&2
      rc=1
      continue ;;
    *)
      url=$raw/hagezi/dns-blocklists/main/wildcard/$name-onlydomains.txt
      header='^# Syntax: Domains' ;;
  esac
  tmp=$(mktemp "$dir/.$name.XXXXXX") || { echo "kept the old copy of $name" >&2; rc=1; continue; }
  # mktemp makes the file private; chmod +rw gives it the usual umask mode, so a
  # proxy that runs as another user can read the list.
  if curl -fsSL --proto =https --proto-redir =https --max-filesize 134217728 \
    --compressed --retry 3 --max-time 120 -o "$tmp" "$url" &&
    head -n 30 "$tmp" | grep -q "$header" &&
    [ "$(grep -vc '^[#!]' "$tmp")" -ge 50 ] &&
    chmod +rw "$tmp" &&
    mv "$tmp" "$dir/$name.txt"; then
    echo "updated $name"
  else
    rm -f "$tmp"
    echo "kept the old copy of $name" >&2
    rc=1
  fi
done
exit $rc
