# Packet lifecycle

Scope these checks to the entry point. A transfer callback can settle balances without ever reading a proof. A successful transaction can carry an application error acknowledgement.

| Boundary | Discriminating check |
| --- | --- |
| Send | Compare stored commitment and sequence before and after the committed transaction. An invalid input should fail before persistence. A message validation test establishes only input rejection. |
| Receive | Correlate destination client and sequence with the source packet. Inspect the receipt separately from the acknowledgement. On application failure check rollback of application writes and the error acknowledgement. For async processing, a receipt can exist before an acknowledgement. |
| Acknowledge | Provide a matching source commitment and proof of the destination acknowledgement. Check application settlement and commitment removal on success. A rejected proof must leave the pre-state intact. |
| Timeout | Establish the destination time at proof height and non-receipt. Exercise just before the deadline and at it, then separate a late proof with a receipt. Test deletion of the commitment only after successful processing. |
| Re-delivery | Through core, replay or try the competing terminal path. Check no second settlement, including after a no-op. Determine the expected return code from this version. Never infer core replay behavior from calling an app twice. |

For v2, use destination Unix **seconds**, the registered client pair and payload ports. The [packet standard](https://github.com/lfdt-ibc/ibc/blob/32818a5847592a5129b8550f49d9d493ac7aaf5d/spec/IBC_V2/core/ics-004-packet-semantics/PACKET.md) permits single-payload implementations. [v11.3.0 validation](https://github.com/lfdt-ibc/ibc-go/blob/v11.3.0/modules/core/04-channel/v2/types/msgs.go#L42-L68) requires one. Verify the [handler preconditions](https://github.com/lfdt-ibc/ibc/blob/32818a5847592a5129b8550f49d9d493ac7aaf5d/spec/IBC_V2/core/ics-004-packet-semantics/PACKET_HANDLER.md) against the target implementation.

For [Classic](https://github.com/lfdt-ibc/ibc/blob/32818a5847592a5129b8550f49d9d493ac7aaf5d/spec/core/ics-004-channel-and-packet-semantics/README.md), check ports, channel, ordering, height with revision and [nanosecond timestamps](https://github.com/lfdt-ibc/ibc-go/blob/v11.3.0/proto/ibc/core/channel/v1/channel.proto#L165-L170). A reached enabled bound can expire the packet. Verify unordered receipt absence versus ordered next-receive sequence. Check closure rules for the specific ordering. Avoid projecting these checks onto v2.
