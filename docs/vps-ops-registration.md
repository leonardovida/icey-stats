# Operating Icey Stats

The host controller manages the running service with the label `vps.app=icey-stats`. It restores the same `icey-stats-data` volume, checks the image revision, and enforces a single writer. Do not start a parallel Compose deployment.

## CI and release

- The public repository uses GitHub-hosted tests with read-only permissions. Pull requests receive no production access.
- Use `uv run scripts/deploy.py deploy` in a clean checkout at the tip of main. The owner-side controller builds the archive and dispatches a one-use request from the private operations repository.
- The admin client connects through SSH to the one running instance. The listener remains private to the container.
- Check `/healthz`, the retained data volume, and the absence of host port bindings after replacing the service. Restore only from a closed DuckDB copy.

## Credentials

The producer is the [Icey usage workflow](https://github.com/leonardovida/icey/blob/main/.github/workflows/usage-stats.yml). Its `ICEY_STATS_INGEST_TOKEN` must match the server's sealed credential. The separate `ICEY_TRAFFIC_TOKEN` reads repository traffic only. Neither credential belongs in this repository or its test jobs. Rotate ingest independently of releases and verify traffic collection and the HTTP 204 response from the producer.
