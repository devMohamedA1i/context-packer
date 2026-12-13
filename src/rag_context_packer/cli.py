"""CLI for rag-context-packer."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import PackableChunk, pack_context


def build_parser():
    p = argparse.ArgumentParser(
        prog="rag-context-packer", description="Pack scored chunks into a token budget."
    )
    p.add_argument("corpus", type=Path, help="JSONL with id/text/score")
    p.add_argument("--budget", type=int, default=4000)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        chunks = []
        for line in args.corpus.read_text(encoding="utf-8").splitlines():
            if line.strip():
                data = json.loads(line)
                chunks.append(
                    PackableChunk(
                        str(data["id"]), str(data.get("text", "")), float(data.get("score", 0))
                    )
                )
        packed = pack_context(chunks, budget_tokens=args.budget)
        print(json.dumps(packed.to_dict(), indent=2) if args.json else packed.text)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
