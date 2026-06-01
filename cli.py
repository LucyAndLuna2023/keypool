#!/usr/bin/env python3
"""KeyPool CLI"""
import sys, json
from engine import pool, PROVIDERS

cmd = sys.argv[1] if len(sys.argv) > 1 else "status"

if cmd == "add":
    provider = sys.argv[2]
    key = sys.argv[3]
    label = sys.argv[4] if len(sys.argv) > 4 else ""
    if provider not in PROVIDERS:
        print(f"Unknown provider. Available: {', '.join(PROVIDERS.keys())}")
        sys.exit(1)
    kid = pool.add_key(provider, key, label)
    status = pool.test_key(kid)
    print(f"Added {kid}: {status}")

elif cmd == "test":
    kid = sys.argv[2]
    status = pool.test_key(kid)
    print(f"{kid}: {status}")

elif cmd == "test-all":
    for kid in pool.keys["keys"]:
        status = pool.test_key(kid)
        info = pool.keys["keys"][kid]
        print(f"{info['provider']:12s} {kid:25s} → {status}")

elif cmd == "best":
    kid, info = pool.get_best()
    if kid:
        print(f"Best: {info['provider']} {kid} ({info.get('label','')})")
    else:
        print("No active keys")

elif cmd == "rotate":
    kid = sys.argv[2]
    new_kid, new_info = pool.rotate(kid)
    if new_kid:
        print(f"Rotated to {new_kid} ({new_info['provider']})")
    else:
        print("No fallback available!")

elif cmd in ("status", ""):
    s = pool.summary()
    print(f"Keys: {s['active']} active / {s['dead']} dead ({s['total']} total)")
    print(f"Checks: {pool.stats['total_checks']} | Rotations: {pool.stats['total_rotations']}")
    print()
    for kid, info in pool.keys["keys"].items():
        status = info.get("status", "?")
        icon = {"active":"🟢","error":"🔴","exhausted":"🟡","untested":"⚪"}.get(status, "?")
        print(f"  {icon} {info['provider']:12s} {kid:25s} {info.get('label','')}")

elif cmd == "providers":
    for p, cfg in PROVIDERS.items():
        print(f"  {p}: {cfg['base']}")

elif cmd == "api":
    # JSON API for web dashboard
    print(json.dumps({"summary": pool.summary(), "keys": pool.keys["keys"], "stats": pool.stats}))

else:
    print(f"Commands: add test test-all best rotate status providers api")
