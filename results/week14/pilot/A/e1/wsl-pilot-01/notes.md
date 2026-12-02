# E1 redaction observations

- Phase: `pilot`; code commit: `c4b8b7eba6646f6db30d6a94976d827c11425d72`.
- Fixed: honeypatched, pool=2; one fresh proxy per sample.
- Nine case/policy conditions x three repetitions = 27 trials; no warmups.
- The preregistered expectations are in `experiments/expected/e1.json`.
- Actual per-request status, handled_by, leaked, redacted and forked are in `raw.json`.
- `summary.csv` separates requests; mismatch and failed attempts stay in raw.json.
- A scenario's original expect is intentionally NOT used to judge policy overrides.
- Simulated secrets are fixed teaching data, not real credentials.
- This is a pilot run, not evidence of the official Windows/macOS main measurement.
- Status: complete.
