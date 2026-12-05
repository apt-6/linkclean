"""Command-line interface for linkclean."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from typing import List, Optional

from . import __version__
from .cleaner import clean_url


def _read_urls(paths: List[str]) -> List[str]:
    if paths:
        return paths
    return [line.strip() for line in sys.stdin if line.strip()]


def _run(args: argparse.Namespace) -> int:
    urls = _read_urls(args.urls)
    results = []
    changed = 0

    for url in urls:
        result = clean_url(
            url,
            remove_tracking=not args.no_tracking,
            redact_secrets=not args.no_secrets,
            keep=args.keep,
            extra_tracking=args.extra,
        )
        if result.changed:
            changed += 1
        results.append(result)

        if args.json:
            continue
        print(result.url)
        if args.explain:
            for change in result.changes:
                if change.kind == "tracking":
                    print(f"  - removed {change.name}")
                elif change.kind == "secret":
                    print(f"  - redacted {change.name}")
                else:
                    print("  - redacted password")

    if args.json:
        payload = [
            {
                "url": result.url,
                "changes": [asdict(change) for change in result.changes],
            }
            for result in results
        ]
        print(json.dumps(payload[0] if len(payload) == 1 else payload, indent=2))

    if args.check:
        return 1 if changed else 0
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="linkclean",
        description="Remove tracking parameters and redact secrets from URLs.",
    )
    parser.add_argument(
        "--version", action="version", version=f"linkclean {__version__}"
    )
    parser.add_argument("urls", nargs="*", metavar="URL")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument("--explain", action="store_true", help="show what changed")
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit with status 1 if any URL would change",
    )
    parser.add_argument(
        "--no-tracking", action="store_true", help="keep tracking parameters"
    )
    parser.add_argument(
        "--no-secrets", action="store_true", help="do not redact secret values"
    )
    parser.add_argument(
        "--keep",
        action="append",
        default=[],
        metavar="NAME",
        help="never remove or redact this parameter (repeatable)",
    )
    parser.add_argument(
        "--extra",
        action="append",
        default=[],
        metavar="NAME",
        help="treat this parameter as tracking (repeatable)",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.urls and sys.stdin.isatty():
        parser.error("provide a URL or pipe one per line on stdin")
    return _run(args)


if __name__ == "__main__":
    raise SystemExit(main())
