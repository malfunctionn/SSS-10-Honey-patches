# E2 synthetic proxy pilot

A fresh loopback proxy receives three ordinary GET requests on separate connections. A test backend requests a handoff for each and supplies HTTP 400 when a handoff fails. All connections remain open until their responses, proxy events and pool state are checked. The production heartbeat trigger is outside this pilot. See experiments/expected/e2.json and raw.json for expectations and individual observations.
