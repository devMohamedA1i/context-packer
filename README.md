# rag-context-packer

Token-budgeted context assembler mitigating "lost in the middle" via edge-weighted ordering.
Written in Python for RAG pipelines and local search, it runs locally and its test suite is fully testable offline.

## Problem

Stuffing ranked chunks into a prompt buries the best evidence in the middle. This packer selects by score under a hard token budget, then places strongest chunks at the edges.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Pack a corpus:

```bash
rag-context-packer chunks.jsonl --budget 4000 --json
```

3. Python API:

```python
from rag_context_packer import PackableChunk, pack_context

packed = pack_context([PackableChunk("a", "text", 1.0)], budget_tokens=100)
print(packed.text)
```

## Architecture

Chunks are selected greedily by descending score until the token budget fills. Selected chunks are reordered best-first/second-best-last alternating inward, countering lost-in-the-middle effects.

## Usage

CLI flags: positional `corpus`, `--budget`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
