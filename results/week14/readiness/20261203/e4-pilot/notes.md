# E4 decoy slot recycle time

Phase: pilot

Code commit: `300f0fb2f2049d4fcd64ecdeb57b732cb55171f5`

Each attempt starts a fresh hpsim proxy (honeypatched, redact=on, pool=1) and forks c1 onto the only decoy with request 2 of cases/fixed/attack.json before timing begins. The interval starts immediately before closing the client connection and ends when GET /pool reports the same slot available (0.01 s polling, READY_TIMEOUT limit). It includes disconnect delivery, release, child exit and startup, READY and polling delay, so it is not a pure process start time or the paper's container recycle time. After timing, a new connection's attack must fork onto the same slot. Raw data include warmups and failed attempts. Warmups are excluded from the summary, and failed timings are null. See raw.json and summary.csv.
