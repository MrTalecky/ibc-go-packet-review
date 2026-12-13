"""Recompute paired exact-label scores and join previously masked human judgments."""
from collections import Counter
import json
from pathlib import Path
import sys
from run import ORDER, digest

KEY = dict(A="ynyn", B="nyny", C="yyny", D="nyyn")


def measure(case, answer):
    result = Counter()
    for i, truth in enumerate(KEY[case], 1):
        guess = {"yes":"y","no":"n","unknown":"?"}[answer[str(i)]]
        result["correct"] += int(guess == truth)
        if i == 4:
            result["spec"] += int(guess == truth)
        else:
            result["gaps"] += int(truth == "n")
            result["miss"] += int(truth == "n" and guess != "n")
            result["fp"] += int(truth == "y" and guess == "n")
            result["abstain"] += int(guess == "?")
    return result


def score(dest):
    grades = dest/"grades.json"
    marked = json.loads(grades.read_text()) if grades.exists() else None
    totals = {(b,e):Counter() for b in ("AB","CD","all") for e in (False,True)}
    tasks = {}
    seen = set()
    for i, (repeat,batch,enabled) in enumerate(ORDER,1):
        result = json.loads((dest/f"{i}.json").read_text())
        assert tasks.setdefault(batch,result["prompt_sha256"]) == result["prompt_sha256"]
        assert set(result["answer"]) == set(batch)
        counts = Counter()
        for letter, answer in result["answer"].items():
            counts.update(measure(letter,answer))
            if marked is not None:
                key = digest(json.dumps(answer,sort_keys=True))[:12]
                seen.add(key)
                grade = marked[key][0]
                assert len(grade)==3 and set(grade) <= {"1","0"}
                counts.update(dict(zip("ESP", map(int,grade))))
        usage = result["usage"]
        counts.update(input=usage["input_tokens"],out=usage["output_tokens"],
                      cached=usage["cached_input_tokens"],tokens=usage["input_tokens"]+usage["output_tokens"])
        for group in (batch,"all"):
            totals[group,enabled].update(counts)
    if marked is not None:
        assert set(marked)==seen
    keys = "correct gaps miss fp abstain spec".split()+ (list("ESP") if marked is not None else [])
    keys += "input cached out tokens".split()
    print("batch mode",*keys)
    for (batch,enabled), counts in totals.items():
        print(batch,"skill" if enabled else "base",*(counts[k] for k in keys))


if __name__ == "__main__":
    score(Path(sys.argv[1]))
