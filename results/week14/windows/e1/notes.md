# E1 redaction observations

- Phase: `main`; code commit: `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`.
- Fixed: honeypatched, pool=2; one fresh proxy per sample.
- Nine case/policy conditions x three repetitions = 27 trials; no warmups.
- The preregistered expectations are in `experiments/expected/e1.json`.
- Actual per-request status, handled_by, leaked, redacted and forked are in `raw.json`.
- `summary.csv` separates requests; mismatch and failed attempts stay in raw.json.
- A scenario's original expect is intentionally NOT used to judge policy overrides.
- Simulated secrets are fixed teaching data, not real credentials.
- Run phase: main. A pilot is not official main measurement evidence.
- Status: complete.
