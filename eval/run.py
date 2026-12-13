"""Small paired Codex experiment. All generated workspaces are disposable."""
from pathlib import Path
import hashlib
import json
import random
import shutil
import subprocess
import sys
import tempfile

from cases import GO, prompt, read, schema

ROOT = Path(__file__).resolve().parent
NAME = "ibc-go-packet-review"
SKILL = ROOT.parent / "skills" / NAME
MODEL = "gpt-6-luna"
FLAGS = ["--ignore-user-config", "--ephemeral", "-s", "read-only", "-m", MODEL,
         "-c", 'model_reasoning_effort="low"', "--json"]
ORDER = [(1, "AB", False), (1, "CD", True), (1, "AB", True), (1, "CD", False),
         (2, "CD", False), (2, "AB", True), (2, "CD", True), (2, "AB", False)]


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def trial(agents, task, batch, enabled):
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        wd = base / "review"
        subprocess.run(["git","init","-q",str(wd)], check=True)
        (wd/"AGENTS.md").write_text(agents)
        if enabled:
            shutil.copytree(SKILL, wd/".agents"/"skills"/NAME)
        output = base / "schema.json"
        output.write_text(json.dumps(schema(batch)))
        proc = subprocess.run(["codex","exec",*FLAGS,"--output-schema",str(output),"-"],
                              cwd=wd, input=task, text=True, capture_output=True, timeout=240)
        events = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        if proc.returncode or not events or events[-1]["type"] != "turn.completed":
            raise RuntimeError(proc.stderr[-500:] + proc.stdout[-600:])
        items = [e["item"] for e in events if e["type"]=="item.completed"]
        messages = [i["text"] for i in items if i["type"]=="agent_message"]
        commands = [i for i in items if i["type"]=="command_execution"]
        # Keep answers and counts only. Avoid writing environment data or tool output.
        if any(i["type"] not in ("agent_message","command_execution","reasoning") for i in items):
            raise RuntimeError("Unexpected event types: "+str([i["type"] for i in items]))
        if any(i.get("exit_code") != 0 or "cat " not in i["command"] or NAME not in i["command"]
               for i in commands) or len(commands) != 1:
            raise RuntimeError(str([(i.get("exit_code"),i.get("command")) for i in commands]))
        loaded = [p.name for p in sorted(SKILL.rglob("*.md"))
                  if any(p.read_text().strip() in i.get("aggregated_output","") for i in commands)]
        if not enabled and commands[0]["aggregated_output"].strip() != "absent":
            raise RuntimeError("Unexpected baseline material")
        return dict(answer=json.loads(messages[-1]), usage=events[-1]["usage"],
                    loaded=loaded, commands=len(commands), prompt_sha256=digest(task))


def main(go, spec, dest):
    dest.mkdir(parents=True, exist_ok=True)
    metadata = dict(cli=subprocess.check_output(["codex","--version"], text=True).strip(),
                    flags=FLAGS, files={str(p.relative_to(ROOT.parent)):digest(p.read_text())
                    for p in [ROOT/"cases.py",ROOT/"run.py",ROOT/"rubric.md",ROOT/"check.py",
                              ROOT/"score.py",*sorted(SKILL.rglob("*.md"))]})
    manifest = dest/"manifest.json"
    if manifest.exists() and json.loads(manifest.read_text()) != metadata:
        raise SystemExit("Changed settings or files. Use a fresh results directory.")
    manifest.write_text(json.dumps(metadata,indent=2)+"\n")
    agents = read(go,GO,"AGENTS.md")
    for idx, (repeat,batch,enabled) in enumerate(ORDER,1):
        path = dest/f"{idx}.json"
        if path.exists():
            continue
        result = trial(agents,prompt(go,spec,batch),batch,enabled)
        path.write_text(json.dumps(result, indent=2)+"\n")
        print(idx, "complete", result["loaded"], flush=True)


def blind(dest):
    entries = []
    for i in range(1,len(ORDER)+1):
        answers = json.loads((dest/f"{i}.json").read_text())["answer"]
        for letter, answer in answers.items():
            entries.append(dict(id=digest(json.dumps(answer,sort_keys=True))[:12],
                                case=letter, evidence=answer["evidence"],plan=answer["plan"]))
    random.SystemRandom().shuffle(entries)
    print(json.dumps(entries,indent=2))


if __name__ == "__main__":
    if len(sys.argv)==3 and sys.argv[1]=="blind":
        blind(Path(sys.argv[2]))
    else:
        main(*map(Path,sys.argv[1:]))
