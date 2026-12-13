# ibc-go-packet-review

Find the assertion that would catch a packet regression. This independent [Agent Skill](https://agentskills.io/specification) helps a reviewer trace a change through an ibc-go test and decide whether that test would fail if the change were reversed.

**Scope** — ICS-20 transfers and callbacks on **ibc-go v11.3.0**, primarily IBC v2. Classic differences are cross-checks. Verify other tags, forks and middleware stacks locally. This project has no affiliation with IBC, Cosmos or the Linux Foundation.

**Pilot result** — the skill remains experimental. Both modes found all four prompted gaps across two additional exercises and their repeats. Proposed test quality tied overall. [See the comparison and its limits](eval/RESULTS.md).

## Install

From your target repository, with this project unpacked or cloned alongside it, choose one destination. Use an empty target directory. Only the skill folder is needed. No service, API key or extra package is required by the skill.

```sh
# Codex and OpenCode
mkdir -p .agents/skills
cp -R ../ibc-go-packet-review/skills/ibc-go-packet-review .agents/skills/

# Claude Code
mkdir -p .claude/skills
cp -R ../ibc-go-packet-review/skills/ibc-go-packet-review .claude/skills/
```

Start a new session. Ask for `ibc-go-packet-review` by name. See the [Codex](https://developers.openai.com/codex/skills/), [Claude Code](https://code.claude.com/docs/en/skills) and [OpenCode](https://opencode.ai/docs/skills/) discovery rules. Host model access and upstream test dependencies are separate.

## Try it

> Use ibc-go-packet-review on the current diff. Which changed packet behaviors could regress while the existing tests still pass? Cite the closest test and propose one minimal assertion per gap.

Or review a released example on the [v11.3.0 checkout](https://github.com/lfdt-ibc/ibc-go/tree/v11.3.0).

> Compare TestOnAckPacket with OnAcknowledgementPacket in modules/apps/transfer/v2. Does the test distinguish each rejection path? Limit the verdict to this test.

**Example finding.** [TestOnAckPacket](https://github.com/lfdt-ibc/ibc-go/blob/v11.3.0/modules/apps/transfer/v2/ibc_module_test.go#L280-L361) checks success, custom error and universal error. It does not isolate [round-trip validation](https://github.com/lfdt-ibc/ibc-go/blob/v11.3.0/modules/apps/transfer/v2/ibc_module.go#L173-L186). Start with a successful acknowledgement, add leading whitespace, and show that the decoder accepts it but emits different bytes. Check rejection specifically at the byte comparison. The [executable example](eval/witnesses/ack_test.go) uses the canonical input as a control.

## Verify the evidence

[Reproduce the comparison](eval/README.md) or inspect the [recorded results](eval/RESULTS.md). The optional evaluation includes two Go regression tests that can run without an agent. The four review exercises use pinned source and specifications. Treat their scores as evidence for those tasks only.

[Skill](skills/ibc-go-packet-review/SKILL.md) · [Packet standard](https://github.com/lfdt-ibc/ibc/tree/main/spec/IBC_V2) · [ICS-20](https://github.com/lfdt-ibc/ibc/tree/main/spec/app/ics-020-fungible-token-transfer) · [Contributing](CONTRIBUTING.md) · [Apache-2.0](LICENSE)
