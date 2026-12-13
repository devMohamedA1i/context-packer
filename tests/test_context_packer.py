import json

from rag_context_packer import PackableChunk, pack_context
from rag_context_packer.cli import main


def test_budget_and_edge_order():
    chunks = [
        PackableChunk("low", "low relevance text", 0.1),
        PackableChunk("best", "best best best", 1.0),
        PackableChunk("mid", "middle middle", 0.5),
        PackableChunk("second", "second second", 0.8),
    ]
    packed = pack_context(chunks, budget_tokens=100)
    assert packed.included[0] == "best"
    assert packed.included[-1] == "second"


def test_budget_omits_overflow():
    chunks = [
        PackableChunk("a", "one two three four five", 1.0),
        PackableChunk("b", "six seven eight nine ten", 0.1),
    ]
    packed = pack_context(chunks, budget_tokens=5)
    assert packed.included == ("a",)
    assert packed.omitted == ("b",)


def test_cli(tmp_path, capsys):
    path = tmp_path / "c.jsonl"
    path.write_text(json.dumps({"id": "a", "text": "hello world", "score": 1}) + "\n")
    assert main([str(path), "--budget", "100", "--json"]) == 0
    assert '"included"' in capsys.readouterr().out
