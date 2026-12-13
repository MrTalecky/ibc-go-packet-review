---
name: ibc-go-packet-review
description: Review an ibc-go diff or test for missing ICS-20 packet regression coverage. Use for send, receive, acknowledgements, timeouts, refunds, replay and callback changes, especially IBC v2 on ibc-go v11.3.0. Excludes relayer operations, contract audits and live transactions.
license: Apache-2.0
---

# Review a packet change

Start with the exact behavior a test should distinguish. A useful finding identifies a change that would break that behavior while the existing assertions still pass.

1. Pin the checkout or supplied revision, Go module, protocol path, app version and encoding. Follow the actual router and middleware order. A transfer payload marked `ics20-1` can travel over v2. Follow local repository instructions. For other releases or Classic, verify each rule in that checkout and flag any unverified assumptions.
2. Read the diff, changed handler and closest tests. Choose a reference by the affected boundary.
   - [Packet lifecycle](references/lifecycle.md) for wire fields, proof timing, commitments, duplicate delivery and core versus app coverage.
   - [Transfer accounting and callbacks](references/transfer.md) for balances, acknowledgements, decoding and middleware failures.
3. For each changed branch, find the earliest gate that can reject the fixture. Trace setup → entry point → state change → assertion. Compare both protocol paths only for shared behavior. Search adjacent suites before calling a gap repository-wide. With excerpts, limit the verdict to the supplied evidence.
4. Ask what would happen if the changed predicate disappeared. If the test would still pass, isolate a discriminating input and one nearby control. Use the smallest layer that can observe the effect. Honor local limits on running tests. Record the exact command and outcome when run.

## Return a review a maintainer can act on

Lead with the highest-impact missing assertion. For each material claim use **covered**, **gap** or **unknown**, with a file and line or test name. State the precondition, action, observable result and what regression it catches. Distinguish a missing test from an implementation defect. Separate protocol requirements from release choices. If the relevant behavior is covered, say which assertion proves it and avoid requesting a duplicate. If context is missing, name the smallest additional source or observation needed.
