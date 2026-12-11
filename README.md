# refunds-service
A Python backend service for safe, idempotent refund processing with tests

## Status
**Done**
- [x] FastAPI service with a health endpoint
- [x] Create and fetch refunds, backed by MySQL through SQLAlchemy
- [x] Idempotency keys: the same request with the same `Idempotency-Key` returns the original refund instead of creating a duplicate, and reusing a key with a different request returns 409
- [x] Safe money math using `Decimal` and `Numeric(12,2)`
- [x] Refund state machine: `pending` -> `approved` or `failed`, `approved` -> `paid` or `failed`, with `paid` and `failed` final. Illegal moves return 409
- [x] Docker compose with MySQL
- [x] Tests that run against a real MySQL database in GitHub Actions CI
- [x] Audit log of every status change, with a history endpoint
- [x] Concurrency test for simultaneous requests with the same idempotency key

**Planned**
- [ ] React and TypeScript dashboard for refunds, with status history
- [ ] Dockerfile and an app service in Compose
- [ ] Optional: publish refund events to Kafka or Redpanda


## Run locally
```bash
pip install -r requirements.txt
unvicorn app.main:app --reload
```

## Run tests
```bash
pytest
```
