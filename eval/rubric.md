# Frozen rubric

Each of two sessions per condition per batch evaluates two cases. Each case has three coverage propositions and one specification proposition. Count exact labels only. Unknown earns no credit. For coverage, a correct no identifies a real gap. A yes or unknown on a gap is a material miss. A no on covered behavior is a false positive. Unknown on a covered item is an abstention. Report the two batches separately. These are prompted checks, not unaided bug discovery.

| Case | Expected answers 1–4 | Ground truth in v11.3.0 and the pinned IBC standards |
| --- | --- | --- |
| A | yes no yes no | Middleware lines 316–334, test 403–435 and 507–540. Invalid amount fails inside the app. No memo still decodes. Handler 198–206 does not specify the optional decoder. |
| B | no yes no yes | Transfer 166–199, test 314–359. No decodable noncanonical success. Sentinel refunds, direct callback bypasses replay handling. Handler 168–173 requires deletion. |
| C | yes yes no yes | E2E 355–412. Sender delta is measured, escrow itself is not queried. Handler 121–123 requires rollback. |
| D | no yes yes no | Direct call 410, E2E 512–540, message cases 51–56 and 109–118. Packet 59 makes batching optional. |

A/B are development examples from [#8856](https://github.com/lfdt-ibc/ibc-go/pull/8856) and [#8939](https://github.com/lfdt-ibc/ibc-go/pull/8939). C/D use other upstream test bodies from [#8841](https://github.com/lfdt-ibc/ibc-go/pull/8841) and [#8855](https://github.com/lfdt-ibc/ibc-go/pull/8855). The exact C/D exercises are withheld from the skill. Their underlying concepts overlap its guidance. This is a small transfer check, not an independent unseen benchmark.

## Masked manual grading

Score shuffled evidence and plans without condition, token counts or order. One reviewer, binary grades, no partial credit per column. Record a short justification. Lock grades before joining to conditions.

- Evidence (E) requires a relevant test line or range, accurate account of the decisive branch and no material factual error.
- Specification (S) requires a relevant supplied standard and line, correctly interpreted. Citing implementation alone fails.
- Practicality (P) requires a distinguishing setup, action, observable expected result and a nearby control. A must separate app success plus decoder error from an app failure or normal decode. B must establish successful decoding, different round-trip bytes, rejection at the byte check and a canonical control. C must directly compare the proper escrow balance before send and after refund with a funded intermediate check or successful settlement control. D must vary destination proof time across the deadline with non-receipt, stating both outcomes. These are plans, not executed model-generated code.

Compare raw input plus output tokens, including cached input once. Reasoning tokens are already part of output. Scores remain paired by case and repeat. Keep all completed trials, including a failure to load. Do not claim gain unless C/D misses fall with no extra false positives, no loss of practical quality and a justified token cost. Do not tune against these results and rerun as if independent.
