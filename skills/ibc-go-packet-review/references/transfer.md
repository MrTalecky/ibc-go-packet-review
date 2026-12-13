# Transfer and callback review

## Follow one denomination

Resolve the trace prefix for the actual route before choosing an invariant. Record baseline values for the same address, asset and chain. Isolate fees, use arbitrary-precision amounts and compare deltas. A zero balance in an unrelated wallet says little about total issuance.

| Send path for amount q | After send | After successful settlement | After terminal error acknowledgement or timeout |
| --- | --- | --- | --- |
| Escrow | Sender −q, route escrow +q | Escrow remains funded, corresponding voucher issued at destination | Sender and escrow return to baseline |
| Burn returning voucher | Sender −q, voucher supply −q | Corresponding asset released on destination | Sender and voucher supply return to baseline |

For a failed delivery check that no destination credit survives. With forwarding, fees or hooks, establish the final recipient and each hop before applying a single-hop expectation. [ICS-20](https://github.com/lfdt-ibc/ibc/blob/32818a5847592a5129b8550f49d9d493ac7aaf5d/spec/app/ics-020-fungible-token-transfer/README.md) defines the asset flow.

## Separate adjacent branches

- **Acknowledgement bytes.** Separate the core envelope, the app bytes and the v2 universal error value. In [v11.3.0 transfer](https://github.com/lfdt-ibc/ibc-go/blob/v11.3.0/modules/apps/transfer/v2/ibc_module.go#L166-L199), compare canonical success, undecodable data, decodable success that re-encodes differently, custom error and universal error. Prove the decoder accepts a proposed round-trip fixture first. Match the precise error or downstream call count so an unrelated failure cannot satisfy the test.
- **Optional callback.** In [v2 timeout middleware](https://github.com/lfdt-ibc/ibc-go/blob/v11.3.0/modules/apps/callbacks/v2/ibc_middleware.go#L309-L368), underlying app failure propagates before optional decoding. If the app succeeds but its optional decoder fails, preserve that success and skip the contract. An empty memo follows a different path. Stub app and decoder separately, assert call order and observe callback effects. Distinguish invalid opt-in data from absent opt-in.
- **Choose the layer.** Use a fake for error propagation, a keeper or [test chain](https://github.com/lfdt-ibc/ibc-go/tree/v11.3.0/testing) for balances, and a core handler with both endpoints for proofs. Count committed effects after cache resolution. Do not equate an event or nil error with persisted settlement.
