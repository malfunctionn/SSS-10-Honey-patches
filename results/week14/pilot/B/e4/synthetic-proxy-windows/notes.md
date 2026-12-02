# E4 synthetic proxy pilot

Initial integration run preserved alongside the E2 diagnostic run.
The matched run after the E2 fixture correction is in synthetic-proxy-windows-v2.

A test backend hands off an ordinary GET before timing begins. The interval starts immediately before closing the client connection and ends when GET /pool reports the same slot available. It includes disconnect delivery, release, child exit and startup, READY and polling delay. Raw data include warmups and failed attempts. Warmups are excluded from the summary, and failed timings are null. See raw.json and summary.csv.
