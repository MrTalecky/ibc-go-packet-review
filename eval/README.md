# Reproduce the packet review evaluation

Use Python 3.10+ and Git. Run from the repository root. No Python packages are needed.

## 1. Audit the saved experiment offline

```sh
python3 eval/verify.py eval/results
python3 eval/score.py eval/results
```

[Results](RESULTS.md) · [Grading rules](rubric.md) · [Final answers and token counters](results/) · [Cases and exact source ranges](cases.py)

The manifest hashes the frozen evaluation inputs. Each result stores the prompt hash, final structured answer, command count, files observed in tool output and usage. Hashes check consistency, not authenticity. The archive excludes session logs, private reasoning and account data.

## 2. Reconstruct the inputs

Obtain the two public repositories in an empty working directory outside this checkout. The runner reads Git objects by full commit ID. No current-branch fallback is used.

```sh
upstream=$(mktemp -d)
fetch_pin() {
  git init -q "$upstream/$1" &&
  git -C "$upstream/$1" fetch --depth 1 "https://github.com/lfdt-ibc/$1.git" "$2" &&
  git -C "$upstream/$1" checkout -q --detach FETCH_HEAD
}
fetch_pin ibc-go 870fd45d86fdc105a61a8b5e862d97ea866bacac
fetch_pin ibc 32818a5847592a5129b8550f49d9d493ac7aaf5d
python3 eval/verify.py eval/results "$upstream/ibc-go" "$upstream/ibc"
```

## 3. Test the two historical branches without a model

```sh
python3 eval/check.py "$upstream/ibc-go"
```

This optional step runs upstream Go code. It requires the toolchain in [go.mod](https://github.com/lfdt-ibc/ibc-go/blob/v11.3.0/go.mod) and may download dependencies. The checker requires a clean checkout. Temporary Go overlays add [two original tests](witnesses/) and then restore one historical behavior at a time. Each test must pass on the tag and fail with the expected diagnostic on its corresponding mutation. A compilation failure or missing test fails the checker. The mutations approximate individual pre-fix branches on a common release. They do not reconstruct entire historical commits.

The callback probe isolates optional decoding from the app result. The acknowledgement probe verifies decoder acceptance and distinguishes two errors that share a type. Neither test sends a transaction, starts Docker or runs the E2E suite. The E2E cases are source reviews only.

## 4. Repeat the agent comparison

Optional. Requires an authenticated Codex CLI supporting the flags and model in [run.py](run.py). Check availability and quota first. One complete run uses eight model sessions. Model usage can incur charges. Use an environment without unrelated personal skills for a new study. The CLI ignores user config but can still load global instructions or skills. The published run used the same local account and environment for both arms.

```sh
out=eval/local-repeat
python3 eval/run.py "$upstream/ibc-go" "$upstream/ibc" "$out"
python3 eval/run.py blind "$out" > "$out/masked.json"
```

Use a new directory per experiment. Retrying in the same directory skips completed files. Keep a log of any interrupted sessions. Never substitute a different model midway. If the requested model is unavailable, predeclare a new model for **both** arms and report a separate experiment.

The reviewer sees only numbered excerpts, pinned standard sections and the tag's original AGENTS.md. Each call starts in a fresh temporary Git directory. Both conditions run the same read-only shell check. Only the treatment contains the installed skill. Both references are explicitly read for a controlled exposure. This measures the effect of supplying those instructions, not autonomous discovery. Paths are isolated by construction and the prompt restricts other tools. This is not a security sandbox for hostile code.

Before reading raw results, give the shuffled file and rubric to a grader. Save an object mapping each masked ID to a three-digit evidence, specification and practicality grade plus a reason in `$out/grades.json`. Example shape:

```json
{"0123456789ab": ["110", "Grounded and cited, but missing a comparison input."]}
```

```sh
python3 eval/verify.py "$out" "$upstream/ibc-go" "$upstream/ibc"
python3 eval/score.py "$out"
```

Without a grades file the scorer omits manual metrics. Check any missing skill load before interpreting scores. Keep the failed exposure in the record. The API offers no fixed sampling seed here. Reproducing the materials and scoring is deterministic. Regenerating prose and token counts is not.
