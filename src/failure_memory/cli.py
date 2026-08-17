"""CLI for failure-memory."""

from __future__ import annotations

import json
import sys

from .store import FailureStore
from .match import check_action, failure_report


def _utf8_stdout() -> None:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def main(argv: list[str] | None = None) -> None:
    args = list(argv) if argv is not None else sys.argv[1:]
    if not args or args[0] in ("--help", "-h"):
        print("failure-memory — failure memory + pre-action gate (Memory-as-Governance)")
        print("\nUsage:")
        print("  failure-memory record '<action>' --failure '<what went wrong>' --fix '<fix>' [--sig k1,k2]")
        print("  failure-memory check '<action>' [--json]")
        print("  failure-memory verify <id>")
        print("  failure-memory list [--json]")
        sys.exit(0)

    store = FailureStore()
    cmd = args[0]

    if cmd == "record" and len(args) >= 2:
        action = args[1]
        failure = ""
        fix = ""
        sigs: list[str] = []
        for i, a in enumerate(args):
            if a == "--failure" and i + 1 < len(args): failure = args[i + 1]
            elif a == "--fix" and i + 1 < len(args): fix = args[i + 1]
            elif a == "--sig" and i + 1 < len(args): sigs = [s.strip() for s in args[i + 1].split(",")]
        r = store.record(action, failure, fix, sigs)
        print(f"recorded {r.failure_id}: {r.action} (verified={r.verified})")

    elif cmd == "check" and len(args) >= 2:
        result = check_action(store, args[1])
        if "--json" in args:
            print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        else:
            icon = "⛔" if result.should_block else ("🟡" if result.matched else "✅")
            print(f"  {icon} {result.message}")
        sys.exit(1 if result.should_block else 0)  # verified-match blocks CI

    elif cmd == "verify" and len(args) >= 2:
        ok = store.verify(args[1])
        print(f"verified: {ok}")
        sys.exit(0 if ok else 1)

    elif cmd == "list":
        items = failure_report(store)
        if "--json" in args:
            print(json.dumps(items, indent=2))
        else:
            for it in items:
                mark = "✅" if it["verified"] else "📝"
                print(f"  {mark} {it['id']} {it['action'][:50]} sigs={it['signatures']}")

    else:
        print(f"Unknown: {cmd}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    _utf8_stdout()
    main()
