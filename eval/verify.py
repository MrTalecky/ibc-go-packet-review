"""Audit the recorded inputs without invoking a model. Optionally reconstruct prompts."""
from pathlib import Path
import json
import sys
from run import FLAGS, ORDER, ROOT, SKILL, digest, prompt
from score import KEY, measure


def verify(dest, *repos):
    if not __debug__:
        raise SystemExit("Run without -O so assertions are active")
    manifest = json.loads((dest / "manifest.json").read_text())
    assert manifest["flags"] == FLAGS
    for name, sha in manifest["files"].items():
        assert digest((ROOT.parent / name).read_text()) == sha, name
    # Compare the scoring key with the independently readable rubric.
    for case, truth in KEY.items():
        labels = ["yes" if t == "y" else "no" for t in truth]
        assert f"| {case} | {' '.join(labels)} |" in (ROOT / "rubric.md").read_text()
        assert measure(case, dict(zip("1234", labels)))["correct"] == 4
    check = measure("A", dict(zip("1234", ["no","yes","unknown","yes"])))
    assert (check["fp"], check["miss"], check["abstain"], check["correct"]) == (1,1,1,0)
    expected = sorted(p.name for p in SKILL.rglob("*.md"))
    prompts = {}
    pairs = set()
    for i, key in enumerate(ORDER, 1):
        repeat, batch, enabled = key
        data = json.loads((dest/f"{i}.json").read_text())
        assert key not in pairs
        pairs.add(key)
        assert set(data["answer"]) == set(batch)
        assert data["commands"] == 1
        assert sorted(data["loaded"]) == (expected if enabled else []), i
        assert prompts.setdefault(batch, data["prompt_sha256"]) == data["prompt_sha256"]
        assert 0 <= data["usage"]["cached_input_tokens"] <= data["usage"]["input_tokens"]
        for answer in data["answer"].values():
            assert set(answer) == {"1","2","3","4","plan","evidence"}
            assert answer["plan"] and answer["evidence"]
    assert pairs == {(r,b,e) for r in (1,2) for b in ("AB","CD") for e in (True,False)}
    if repos:
        go, spec = repos
        for batch, sha in prompts.items():
            assert digest(prompt(go, spec, batch)) == sha
        print("Reconstructed both prompt hashes from upstream Git objects.")
    print("Verified local file hashes, paired inputs, skill reads, response shape and scoring key.")


if __name__ == "__main__":
    verify(*map(Path,sys.argv[1:]))
