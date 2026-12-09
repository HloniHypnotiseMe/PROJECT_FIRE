"""Network and scope guardrails. Deny private-network targets and unsafe redirects."""
from __future__ import annotations
import ipaddress
import socket
from urllib.parse import urlsplit, urlunsplit

class UnsafeTarget(ValueError):
    pass

def normalize_url(url: str) -> str:
    parts = urlsplit(url.strip())
    if parts.scheme.lower() not in {"http", "https"}:
        raise UnsafeTarget("Only http and https URLs are supported")
    if not parts.hostname or parts.username or parts.password:
        raise UnsafeTarget("URL must have a hostname and must not contain credentials")
    if parts.port not in (None, 80, 443):
        raise UnsafeTarget("Non-standard ports are blocked by default")
    host = parts.hostname.encode("idna").decode("ascii").lower().rstrip(".")
    if host in {"localhost", "localhost.localdomain"} or host.endswith(".localhost"):
        raise UnsafeTarget("Localhost targets are blocked")
    try:
        addresses = {item[4][0] for item in socket.getaddrinfo(host, parts.port or (443 if parts.scheme == "https" else 80), type=socket.SOCK_STREAM)}
    except socket.gaierror as exc:
        raise UnsafeTarget(f"DNS resolution failed: {exc}") from exc
    if not addresses:
        raise UnsafeTarget("Hostname did not resolve")
    for address in addresses:
        ip = ipaddress.ip_address(address.split("%", 1)[0])
        if not ip.is_global:
            raise UnsafeTarget(f"Non-public network address blocked: {ip}")
    path = parts.path or "/"
    return urlunsplit((parts.scheme.lower(), host, path, parts.query, ""))

def in_scope(url: str, root_host: str) -> bool:
    return (urlsplit(url).hostname or "").lower().rstrip(".") == root_host.lower().rstrip(".")
