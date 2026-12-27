#!/usr/bin/env python3
"""Read the live AARN OpenAPI document and list its paths.

Standard library only (urllib, json). Read-only: one GET request, no token.

Usage:
  python examples/openapi_read.py
  python examples/openapi_read.py --base https://astelvion.com/aarn
  python examples/openapi_read.py --json      # print the parsed document's info block as JSON
"""
import argparse
import json
import sys
import urllib.error
import urllib.request

DEFAULT_BASE = "https://astelvion.com/aarn"
METHODS = ("get", "post", "put", "patch", "delete")


def fetch(url: str, timeout: int = 30) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="List the paths in AARN's OpenAPI document.")
    parser.add_argument("--base", default=DEFAULT_BASE, help="AARN base URL (default: %(default)s)")
    parser.add_argument("--json", action="store_true", help="print the info block as JSON and exit")
    args = parser.parse_args()

    url = args.base.rstrip("/") + "/openapi.json"
    try:
        doc = fetch(url)
    except urllib.error.HTTPError as exc:
        print("HTTP %s while fetching %s" % (exc.code, url), file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print("Could not fetch %s: %s" % (url, exc.reason), file=sys.stderr)
        return 1
    except ValueError as exc:
        print("Response from %s is not JSON: %s" % (url, exc), file=sys.stderr)
        return 1

    info = doc.get("info") or {}
    if args.json:
        print(json.dumps({"openapi": doc.get("openapi"), "info": info, "servers": doc.get("servers")},
                         ensure_ascii=False, indent=2))
        return 0

    print("OpenAPI %s — %s v%s" % (doc.get("openapi", "?"), info.get("title", "?"), info.get("version", "?")))
    for server in doc.get("servers") or []:
        print("server:", server.get("url"))
    paths = doc.get("paths") or {}
    operations = 0
    for path, item in paths.items():
        if not isinstance(item, dict):
            continue
        for method in METHODS:
            op = item.get(method)
            if not isinstance(op, dict):
                continue
            operations += 1
            summary = (op.get("summary") or "").strip()
            print("%-6s %-24s %s" % (method.upper(), path, summary))
    print("%d paths, %d operations" % (len(paths), operations))
    return 0


if __name__ == "__main__":
    sys.exit(main())
