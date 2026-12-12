# infra-caddy-compose-kit

Production Docker Compose + Caddy stack with automatic HTTPS, compression, restricted app ports, and clean reloads.

Built in Python for DevOps, application security, and backend infrastructure—container-ready, auditable, and tested offline.

## Problem

Hand-written reverse proxies drift: apps publish host ports, HTTPS is forgotten, and restarts are unmanaged. This kit ships a validated baseline and checker.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Validate the bundled stack:

```bash
infra-caddy-compose-kit --compose docker-compose.yml --caddyfile Caddyfile --fail-on-findings
```

3. Run it (set your DNS and email first):

```bash
docker compose up -d
```

## Architecture

The `app` service is exposed only on the Compose network. Caddy publishes 80/443, terminates TLS automatically, enables gzip/zstd, mounts the Caddyfile read-only, and persists certificate/config volumes.

## Usage

```python
from infra_caddy_compose_kit import validate_files

report = validate_files("docker-compose.yml", "Caddyfile")
print(report.ok, report.services)
```

CLI flags: `--compose`, `--caddyfile`, `--format {text,json}`, and `--fail-on-findings`.

## License

Apache-2.0. See [LICENSE](LICENSE).
