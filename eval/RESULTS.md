# Packet review pilot · 13 December 2026

**Decision: keep the executable examples and label the skill experimental.** The skill condition gave three more correct labels across 32 decisions. It did not reduce misses in the additional cases C/D. Both arms proposed six practical tests in eight attempts. The predeclared criterion for recommending the skill was not met.

## Paired observations

| Metric | Without skill | With skill |
| --- | ---: | ---: |
| Exact answers, including specification questions | 27/32 | 30/32 |
| Correct coverage judgments | 22/24 | 23/24 |
| Prompted gaps identified | 8/10 | 9/10 |
| Material misses by label | 2 | 1 |
| Covered assertions incorrectly called gaps | 0/14 | 0/14 |
| Correct specification labels | 5/8 | 7/8 |
| Accurate, grounded evidence in the prose | 8/8 | 8/8 |
| Relevant specification citations in the prose | 7/8 | 8/8 |
| Practical proposed tests | 6/8 | 6/8 |
| Input tokens, including cached | 223,717 | 233,379 |
| Cached input, already counted | 110,848 | 112,384 |
| Output tokens | 2,216 | 2,378 |
| Total reported tokens | 225,933 | 235,757 |

The difference was **+9,824 tokens (+4.35%)** across four sessions per arm. The CLI counts repeated context across model turns. This is neither a price estimate nor the size of the skill. No failed pilot calls or verification work enter these totals.

| Batch and repeat | Baseline file | Skill file | Correct labels, baseline → skill | Practical plans, baseline → skill | Tokens, baseline → skill |
| --- | --- | --- | ---: | ---: | ---: |
| A/B · 1 | [1](results/1.json) | [3](results/3.json) | 6 → 7 | 2 → 2 | 56,604 → 55,769 |
| A/B · 2 | [8](results/8.json) | [6](results/6.json) | 6 → 7 | 2 → 2 | 56,686 → 58,333 |
| C/D · 1 | [4](results/4.json) | [2](results/2.json) | 8 → 8 | 1 → 2 | 56,255 → 60,817 |
| C/D · 2 | [5](results/5.json) | [7](results/7.json) | 7 → 8 | 1 → 0 | 56,388 → 60,838 |

### What changed

- **A · optional decoder.** All three missed coverage labels in the study were answers to A2. In each, the explanation still recognized the untested branch. The [first skill response](results/3.json) even corrects itself in prose while retaining the wrong structured answer. The difference in label recall does not establish a difference in finding the underlying problem.
- **B · acknowledgement bytes.** Both modes identified the gap and proposed a comparison against canonical success. Some responses suggested reordering JSON fields. A single-field success has nothing to reorder. The [executable probe](witnesses/ack_test.go) uses whitespace and explicitly checks that it decodes. Three B4 labels were unknown despite prose recognizing the core deletion rule.
- **C · invalid recipient.** Both modes recognized that a wallet balance does not directly measure escrow. Only [one plan](results/2.json) also verified the intermediate escrow increase. One baseline C4 answer abstained despite correctly citing rollback.
- **D · timeout.** Both modes judged all eight D labels per arm correctly. [One skill plan](results/7.json) compared two already-expired deadlines. A discriminating control needs a proof from before the deadline. The [tagged keeper](https://github.com/lfdt-ibc/ibc-go/blob/v11.3.0/modules/core/04-channel/v2/keeper/packet.go#L293-L362) compares the verified destination time in seconds against the packet deadline.

**C/D alone:** 15/16 versus 16/16 exact labels, 4/4 gaps found in both arms, zero false positives and 2/4 practical plans in each arm. The only label difference concerns specification interpretation. These cases have little headroom for improvement.

## Experimental record

- Codex CLI 0.166.0, requested model `gpt-6-luna`, low reasoning effort, read-only, ephemeral, 240-second per-call timeout. Same account, original tagged AGENTS.md, standard excerpts, source slices, response schema and prompt hash within each batch. The CLI does not establish an immutable backend snapshot. See [settings and hashes](results/manifest.json).
- Two repeats of two batches per arm. Treatment order reversed across repeats. Each batch contains two tasks in one context. The eight sessions are separate, but the 32 decisions per mode are correlated and refer to only four unique cases.
- A preliminary attempt stopped when a skill read did not meet the command check. Its incomplete pair was excluded before grading. The revised protocol uses the same explicit read command in both arms. All eight scored sessions were run afresh after freezing the [rubric](rubric.md) and runner at Git revision `5af9f544fb834239b51079f4e5ce8018bd758a07`. All four treatment calls read all three skill files. The other four saw no local skill.
- Exact labels were scored mechanically. One AI reviewer who also designed the evaluation graded shuffled explanations and plans with labels, condition, order and usage hidden. [Grades and reasons](results/grades.json) were committed before joining the modes. This is a subjective check with no second rater. The prose grades assess reasoning independently of contradictions in the labels.
- A/B are worked patterns described in the skill. C/D use other upstream test bodies but share the same concepts. These are guided judgments on fixed excerpts with an explicit skill read. They do not measure free-form diff discovery, automatic activation, implementation speed or performance on another model.
- The [two independent Go probes](check.py) passed on v11.3.0 and each failed with the specified diagnostic under its corresponding single-branch mutation. This was repeated on a separately fetched clean checkout with Go 1.26.12. The upstream transfer, callbacks and channel-v2 types tests selected below passed. No Docker E2E run was performed. Model-generated plans were graded as text and were not executed.

```sh
# From the pinned ibc-go root
go test -mod=readonly -count=1 -run 'TestTransferTestSuite/TestOnAckPacket|TestIBCCallbacksTestSuite/TestOnTimeoutPacket|TestTypesTestSuite/TestMsgSendPacketValidateBasic' -v ./modules/apps/transfer/v2 ./modules/apps/callbacks/v2 ./modules/core/04-channel/v2/types
```

[Audit or reproduce the comparison](README.md). A stronger follow-up would use previously unexamined diffs, withhold candidate assertions, run the proposed tests against paired implementations and use a second independent grader.


## Client checks

The Codex skill validator accepted the metadata. Claude Code 2.1.250 passed `claude plugin validate --strict skills`. OpenCode 1.3.3 discovered the project skill through `.agents/skills` in a clean configuration. An initial OpenCode run encountered incompatible provider settings in the existing user configuration, which was left unchanged. Only Codex was used for behavioral trials.
