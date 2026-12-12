"""Validate a production Caddy + app Docker Compose stack."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True, slots=True)
class Finding:
    rule: str
    message: str

    def to_dict(self):
        return {"rule": self.rule, "message": self.message}


@dataclass(frozen=True, slots=True)
class ValidationReport:
    findings: tuple[Finding, ...]
    services: tuple[str, ...]

    @property
    def ok(self):
        return not self.findings

    def to_dict(self):
        return {
            "ok": self.ok,
            "services": list(self.services),
            "findings": [f.to_dict() for f in self.findings],
        }


def load_compose(path):
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict) or not isinstance(data.get("services"), dict):
        raise ValueError("compose file must contain a services mapping")
    return data


def validate_compose(data):
    findings = []
    services = data.get("services") or {}
    names = tuple(sorted(services))
    if "caddy" not in services:
        findings.append(Finding("missing_caddy", "caddy service is required"))
    if "app" not in services:
        findings.append(Finding("missing_app", "app service is required"))
    caddy = services.get("caddy") or {}
    ports = [str(p) for p in caddy.get("ports", [])]
    if not any(p.split(":")[0].strip('"') == "80" for p in ports):
        findings.append(Finding("missing_http_port", "caddy must publish host port 80"))
    if not any(p.split(":")[0].strip('"') == "443" for p in ports):
        findings.append(Finding("missing_https_port", "caddy must publish host port 443"))
    volumes = [str(v) for v in caddy.get("volumes", [])]
    if not any("Caddyfile" in v for v in volumes):
        findings.append(
            Finding("missing_caddyfile_mount", "mount ./Caddyfile into the caddy service")
        )
    app = services.get("app") or {}
    expose = [str(p) for p in app.get("expose", [])]
    ports_app = [str(p) for p in app.get("ports", [])]
    if ports_app:
        findings.append(
            Finding("app_port_published", "app should use expose, not host ports, behind caddy")
        )
    if not expose and not ports_app:
        findings.append(
            Finding("missing_app_expose", "app should declare expose for the container port")
        )
    depends = caddy.get("depends_on") or []
    if isinstance(depends, dict):
        depends = list(depends)
    if "app" in services and "app" not in depends:
        findings.append(Finding("missing_dependency", "caddy should depend on app"))
    if caddy.get("restart") not in {"unless-stopped", "always"}:
        findings.append(
            Finding("restart_policy", "caddy restart policy should be unless-stopped or always")
        )
    return findings, names


def validate_caddyfile(text):
    findings = []
    if "reverse_proxy" not in text:
        findings.append(Finding("missing_reverse_proxy", "Caddyfile must reverse_proxy to the app"))
    if not re.search(r"^[^\s{]+\s*\{", text, re.M):
        findings.append(Finding("missing_site_block", "Caddyfile must contain a site block"))
    if "encode" not in text:
        findings.append(Finding("missing_encode", "enable encode gzip/zstd for responses"))
    if "tls internal" in text and "email" not in text:
        findings.append(
            Finding("tls_email", "set a notification email or use internal TLS deliberately")
        )
    return findings


def validate_files(compose_path, caddyfile_path):
    data = load_compose(compose_path)
    findings, services = validate_compose(data)
    findings += validate_caddyfile(Path(caddyfile_path).read_text(encoding="utf-8"))
    return ValidationReport(tuple(findings), services)
