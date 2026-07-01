# Chaos Testing Guide

## Objective

Simulate network failures and verify that the Offline Edge Sync Engine can recover from outages.

---

## Scenario 1: Simulate Network Failure

Run:

```bash
curl -X POST http://localhost:8474/proxies/backend_proxy/toxics \
-H "Content-Type: application/json" \
-d '{"name":"disconnect","type":"timeout","stream":"downstream","attributes":{"timeout":30000}}'
```

Verify:

```bash
curl http://localhost:8474/proxies
```

Expected:

```json
"toxics":[
  {
    "name":"disconnect",
    "type":"timeout"
  }
]
```

Result:

Backend communication is interrupted.

---

## Scenario 2: Restore Network

Run:

```bash
curl -X DELETE http://localhost:8474/proxies/backend_proxy/toxics/disconnect
```

Verify:

```bash
curl http://localhost:8474/proxies
```

Expected:

```json
"toxics":[]
```

Result:

Backend communication is restored.

---

## Expected Behaviour

During Failure:

* Edge Agent detects failure
* Data stored locally
* Retry logic activated

After Recovery:

* Connection restored
* Stored data synchronized
* PostgreSQL updated

---

## Deliverable

This document provides repeatable commands for simulating and restoring network connectivity for testing purposes.
