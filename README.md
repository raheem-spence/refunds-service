# refunds-service
A Python backend service for safe, idempotent refund processing with tests

## Status
Day 1: project skeleton, health endpoint, and first passing test

## Planned
- Refund requests, with approval and payout steps
- Idempotency keys, so the same request never pays out twice
- Safe money math using Decimal
- Audit log of every state change
- Concurrency tests
- Docker Compose with MySQL
- GitHub Actions CI

## Run locally
```bash
pip install -r requirements.txt
unvicorn app.main:app --reload
```

## Run tests
```bash
pytest
```
