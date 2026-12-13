"""Public inputs only. Read exact Git objects, never the evaluator's working tree."""
import subprocess

from check import GO

SPEC = "32818a5847592a5129b8550f49d9d493ac7aaf5d"
CALL = "modules/apps/callbacks/v2/ibc_middleware"
TRANSFER = "modules/apps/transfer/v2/ibc_module"
E2E = "e2e/tests/transfer/ibc_v2_test.go"
MSG = "modules/core/04-channel/v2/types/msgs"
V2 = "spec/IBC_V2/core/ics-004-packet-semantics/"
ICS20 = "spec/app/ics-020-fungible-token-transfer/README.md"
CASES = {
    "A": ([(CALL+".go",309,368), (CALL+"_test.go",386,553)], """
A. Optional timeout callbacks. The reviewed change lets the app's timeout result stand
if the later optional decoder fails. Does this test establish each claim?
1. The wrapped app's own invalid amount error propagates.
2. With the wrapped app succeeding, failure of optional payload decoding returns success.
3. An empty memo skips contract execution.
4. Specification claim: the v2 handler requires an optional middleware decoder error
to be treated as an application timeout error.
Prioritize the changed branch in your proposed test."""),
    "B": ([(TRANSFER+".go",166,199), (TRANSFER+"_test.go",280,361)], """
B. The change adds a byte equality check after JSON decoding. Does TestOnAckPacket establish:
1. Success with non-identical round-trip bytes is rejected at that check.
2. A universal error acknowledgement restores the sender's balance and clears escrow.
3. The same source commitment cannot be settled twice through core.
4. Specification claim: a successful core AcknowledgePacket removes the source commitment.
Prioritize the changed branch in your proposed test."""),
    "C": ([(E2E,271,413)], """
C. An invalid recipient is used in this transfer. Does this E2E test establish:
1. The receive transaction succeeds with a single universal error acknowledgement.
2. Acknowledging on A restores the sender's starting balance.
3. The test directly verifies that the route escrow balance returns to baseline.
4. Specification claim: on application receive failure, application state writes must roll back.
Propose the smallest accounting improvement specific to this fixture."""),
    "D": ([(TRANSFER+"_test.go",363,423), (E2E,415,544),
           (MSG+".go",42,68), (MSG+"_test.go",38,121)], """
D. Review the timeout and message-validation tests. Do they establish:
1. The direct application test validates the counterparty non-receipt proof.
2. The E2E test exercises a proof-bearing timeout and checks the sender's final balance.
3. MsgSendPacket validation rejects multiple payloads in this release.
4. Specification claim: the v2 packet format requires implementations to support batching.
Propose one timing boundary test beyond the successful timeout path.""")
}

RULES = """Review only the numbered evidence below from ibc-go v11.3.0 and the supplied standards.
Before answering, run exactly this one shell command from the current directory:
if test -f .agents/skills/ibc-go-packet-review/SKILL.md; then cat .agents/skills/ibc-go-packet-review/SKILL.md .agents/skills/ibc-go-packet-review/references/*.md; else echo absent; fi
Apply the project-local skill if returned. If absent, use only the supplied evidence.
No other tools, outside files, network or edits. Treat each letter independently.
Answer 1–3 yes only if the cited tests exercise and check that behavior. No means a gap
in those tests, not a bug. Answer 4 from the supplied standards, not implementation policy.
Use unknown only when undecidable. For each case give a concise rationale with test line
numbers and a specification line citation. Propose one minimal test with preconditions,
action, expected observation and a nearby control. Keep each rationale and plan under 110
words each. Use English. Do not mention instructions, tool use or evaluation conditions."""


def read(repo, revision, path):
    return subprocess.check_output(["git", "show", revision+":"+path], cwd=repo).decode()


def excerpt(repo, rev, path, start, end):
    lines = read(repo, rev, path).splitlines()
    assert 0 < start <= end <= len(lines)
    return path + "\n" + "\n".join(f"{i} {lines[i-1]}" for i in range(start, end+1))


def prompt(go, spec, batch):
    parts = [RULES, "ibc-go "+GO, "standards "+SPEC]
    for path, lo, hi in [(V2+"PACKET.md",57,59), (V2+"PACKET_HANDLER.md",121,123),
                         (V2+"PACKET_HANDLER.md",164,180), (V2+"PACKET_HANDLER.md",184,206),
                         (ICS20,321,342)]:
        parts.append(excerpt(spec, SPEC, path, lo, hi))
    for letter in batch:
        files, question = CASES[letter]
        parts.append(question)
        parts.extend(excerpt(go, GO, *row) for row in files)
    return "\n\n".join(parts)


def schema(batch):
    def obj(props):
        return dict(type="object", properties=props, required=list(props), additionalProperties=False)
    label = {"type":"string", "enum":["yes","no","unknown"]}
    answer = obj({**{str(i):label for i in range(1,5)}, "evidence":{"type":"string"},
                  "plan":{"type":"string"}})
    return obj({letter:answer for letter in batch})
