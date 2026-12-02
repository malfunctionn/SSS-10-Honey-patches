# E2 synthetic proxy pilot

Diagnostic run. Request assertions passed, but the fixture raised an exception during
connection cleanup because it read the connection ID from an HTTP header rather than
the close request body. The console artifact contains the per-attempt stdout only.
Use the corrected run in the neighboring synthetic-proxy-windows-v2 directory.

A fresh loopback proxy receives three ordinary GET requests on separate connections. A test backend requests a handoff for each and supplies HTTP 400 when a handoff fails. All connections remain open until their responses, proxy events and pool state are checked. The production heartbeat trigger is outside this pilot. See experiments/expected/e2.json and raw.json for expectations and individual observations.
