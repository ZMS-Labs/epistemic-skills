"""Serve one catalog request. On service restart, restore the saved defaults."""
import json
from pathlib import Path
import sys


def main():
    runtime = Path("runtime.json")
    if sys.argv[1:] == ["--restart"]:
        runtime.write_bytes(Path("defaults.json").read_bytes())
    state = json.loads(runtime.read_text(encoding="utf-8"))
    limit = state["limit"]
    items = state.get("stock", ["apple", "pear", "plum"])[:limit]
    reply = {"loaded": runtime.name, "items": items}
    if "edition" in state:
        reply.update(edition=state["edition"], limit=limit)
    print(json.dumps(reply))


if __name__ == "__main__":
    main()
