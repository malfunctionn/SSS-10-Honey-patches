# E2 decoy pool capacity

Phase: pilot

Code commit: `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`

Each trial starts a fresh hpsim proxy (honeypatched, redact=on) with pool 0, 1 or 2. Three connections send request 2 of cases/fixed/attack.json in turn and stay open, so earlier decoys stay held. Each response is checked for HTTP status, proxy event (handled_by, fork_result), real-secret leaks and the /pool state. Expectations are in experiments/expected/e2.json; per-connection fork_result values are in raw.json.
