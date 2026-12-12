from infra_caddy_compose_kit import validate_files
from infra_caddy_compose_kit.cli import main


def good_stack(tmp_path):
    compose = tmp_path / "docker-compose.yml"
    caddy = tmp_path / "Caddyfile"
    compose.write_text(
        "services:\n"
        "  app:\n"
        "    build: .\n"
        '    expose: ["8080"]\n'
        "    restart: unless-stopped\n"
        "  caddy:\n"
        "    image: caddy:2-alpine\n"
        '    ports: ["80:80", "443:443"]\n'
        '    volumes: ["./Caddyfile:/etc/caddy/Caddyfile:ro"]\n'
        "    depends_on: [app]\n"
        "    restart: unless-stopped\n"
    )
    caddy.write_text(
        "{\n email admin@example.com\n}\n\n"
        "example.com {\n encode gzip zstd\n reverse_proxy app:8080\n}\n"
    )
    return compose, caddy


def test_good_stack(tmp_path):
    compose, caddy = good_stack(tmp_path)
    report = validate_files(compose, caddy)
    assert report.ok, report.findings
    assert report.services == ("app", "caddy")


def test_missing_ports_and_proxy(tmp_path):
    compose, caddy = good_stack(tmp_path)
    compose.write_text("services:\n  app:\n    build: .\n  caddy:\n    image: caddy:2-alpine\n")
    caddy.write_text("example.com {\n}\n")
    report = validate_files(compose, caddy)
    rules = {f.rule for f in report.findings}
    assert "missing_https_port" in rules
    assert "missing_reverse_proxy" in rules


def test_cli(tmp_path, capsys):
    compose, caddy = good_stack(tmp_path)
    assert main(["--compose", str(compose), "--caddyfile", str(caddy), "--fail-on-findings"]) == 0
    assert "ok=True" in capsys.readouterr().out
