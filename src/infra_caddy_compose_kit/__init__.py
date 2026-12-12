"""Caddy Compose stack validation."""

from .core import (
    ValidationReport,
    load_compose,
    validate_caddyfile,
    validate_compose,
    validate_files,
)

__version__ = "0.1.0"
__all__ = [
    "ValidationReport",
    "load_compose",
    "validate_caddyfile",
    "validate_compose",
    "validate_files",
]
