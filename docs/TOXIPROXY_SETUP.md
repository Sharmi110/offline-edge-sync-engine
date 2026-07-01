# Toxiproxy Setup Guide

## Objective

Toxiproxy is used to simulate network failures between services in the Offline Edge Sync Engine project.

This allows testing of:

* Network outages
* Connection timeouts
* Retry mechanisms
* Offline data storage
* Recovery and synchronization

## Architecture

Normal Flow:

Edge Agent → Backend API → PostgreSQL

Chaos Testing Flow:

Edge Agent → Toxiproxy → Backend API → PostgreSQL

## Docker Compose Service

```yaml
toxiproxy:
  image: shopify/toxiproxy
  ports:
    - "8474:8474"
    - "8666:8666"
```

## Start Services

```bash
docker compose up -d
```

## Verify Toxiproxy

```bash
curl http://localhost:8474/proxies
```

Expected Output:

```json
{}
```

## Create Backend Proxy

```bash
curl -X POST http://localhost:8474/proxies \
-H "Content-Type: application/json" \
-d '{"name":"backend_proxy","listen":"0.0.0.0:8666","upstream":"backend:8000"}'
```

## Verify Proxy

```bash
curl http://localhost:8474/proxies
```

Expected Output:

backend_proxy should appear in the response.

## Status

Toxiproxy successfully integrated into Docker Compose and verified.
