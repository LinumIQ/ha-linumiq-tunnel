"""
LinumIQ Tunnel - device pairing management web UI (frp-mgr).

Runs on the Home Assistant ingress port (8099), only reachable via the
Supervisor's ingress proxy at 172.30.32.2 (IngressGuard: client IP from the
TCP peer, never from headers - not even loopback by default, so the
unprivileged frpc user cannot drive the panel; every POST must also carry
the panel's CSRF token or be same-origin as the browser reports it - CSRF).
Provides a browser-based device-authorization pairing flow so users never
touch tokens or subdomains in the app configuration.

Plain Starlette (no FastAPI/pydantic); the Python dependencies are pinned
with hashes in requirements.txt and installed into a virtualenv in the image.

Pairing flow:
  1. User clicks "Start pairing" -> POST /api/device/code at app_base. Every
     value of the response is validated (config.parse_pairing_response)
     before it is stored or rendered: a malformed or foreign link, user code,
     device code or interval rejects the pairing.
  2. Panel shows the user_code (in the page body only - never in a URL or a
     log line) + a link to verification_uri_complete.
  3. User opens the link in a browser, signs in, approves the device.
  4. Panel polls /api/device/token until approved and stores the device
     token immediately (it is minted exactly once).
  5. Panel fetches GET /api/device/tunnel ({subdomain, token, server_addr,
     server_port, domain_base, server_name, server_ca_pem,
     account_email_masked}), persists it in /data/frp-state.json, renders
     /data/frpc.toml (+ /data/frps-ca.pem, pinned) and restarts frpc.

frpc.toml is also re-rendered from the persisted state on every frpc
(re)start (see config.py and the frpc s6 service), so "Refresh tunnel
config" or re-pairing picks up changed server values. Precedence of the
frpc settings: explicitly set app option > server-provided value >
built-in default (details in config.py).

Companion integration (DESIGN of the repository split, section 7): the same
port serves ``GET /integration/v1/status``, a read-only status document for
the "LinumIQ Tunnel" integration in Home Assistant Core. Its requests are
told apart from the panel's in IngressGuard, from the ASGI scope alone
(integration_api.check: Core's address ``INTEGRATION_CLIENTS`` plus the
bearer token in /data/integration_token); the panel's rules and its CSRF
check are not involved and stay as they are. At start the panel announces
host, port and token to the Supervisor (``POST /discovery``, service
``linumiq_tunnel``). The document carries no secret (integration_status).

A background thread refreshes the tunnel configuration exactly like the
"Refresh tunnel config" button: at start-up, every 12-24 h (random jitter;
this also keeps the device's ``last_used_at`` fresh against the server's
inactivity expiry) and after repeated frpc login failures with the current
configuration (CA or token rotated server-side), as reported by the frpc log
watcher (frpclog.py). The panel shows the frps certificate as "verified" only
after frpc has logged in with the pinned CA.

Tokens (device token, frp tunnel token) are NEVER logged or returned by
any endpoint of this panel; backend text is sanitised (config.sanitize_text)
before it reaches a log line or a banner, and the panel never follows HTTP
redirects (the device token must only ever go to app_base).
"""
from __future__ import annotations

import hmac
import http.client
import ipaddress
import json
import logging
import os
import random
import re
import secrets
import subprocess
import threading
import time
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, Optional, Tuple
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener
from urllib.request import Request as URLRequest

from starlette import status
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import Headers
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse, RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

import config as cfg
import frpclog
import integration_api

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

LOG = logging.getLogger("frp-mgr")
logging.basicConfig(
    level=os.environ.get("FRP_MGR_LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

PATHS = cfg.default_paths()

# Options cannot change while the app runs (Supervisor restarts the
# app on every option change), so they are read once at start-up. Invalid
# options never crash the panel: they are ignored (next precedence layer),
# logged by config.py and shown as a banner until fixed (OPTION_ERRORS).
OPTIONS, OPTION_ERRORS = cfg.load_options_report(PATHS)
_BASE = cfg.effective_settings(OPTIONS, {})
APP_BASE = _BASE.app_base
API_BASE = _BASE.api_base

# Options whose invalid value blocks every backend call: falling back to the
# production app_base would silently pair a dev/test install with production
# (and send its device token there).
BLOCKING_OPTIONS = ("app_base", "options.json")

FRPC_SERVICE = "/run/service/frpc"
USER_AGENT = "linumiq-tunnel-app"
#: Status file of the frpc log watcher (frpclog.py).
FRPC_STATUS = frpclog.default_status_path()
#: Largest backend response body read (the biggest legitimate one, a tunnel
#: response with a CA bundle, is < 70 KiB).
MAX_RESPONSE_BYTES = 256 * 1024

#: Automatic tunnel refresh: periodic interval (seconds, uniformly random in
#: this range), retry delay after a failed one, and the frpc login-failure
#: trigger (consecutive failures with the current configuration; at most
#: once per backoff interval, doubling from the first to the second value
#: while the failures continue).
AUTO_REFRESH_INTERVAL = (12 * 3600, 24 * 3600)
AUTO_REFRESH_RETRY = 3600
LOGIN_FAILURE_THRESHOLD = 3
LOGIN_FAILURE_BACKOFF = (600, 6 * 3600)
AUTO_REFRESH_TICK = 30


def _parse_allowed_clients(raw: str) -> list:
    """IPs and/or CIDR networks allowed to reach the panel."""
    nets = []
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        try:
            nets.append(ipaddress.ip_network(item, strict=False))
        except ValueError:
            LOG.error("Ignoring invalid ALLOWED_INGRESS_IPS entry %.60r", item)
    return nets


# Home Assistant Supervisor's ingress proxy - and nothing else by default.
# Loopback is deliberately NOT allowed: the unprivileged frpc user (and any
# other process in the container) could otherwise drive the panel
# (refresh, unpair, ...) via 127.0.0.1. The container environment is not
# user-configurable under Supervisor; the variable only exists for running
# the image outside Supervisor (E2E harness / smoke test: 127.0.0.1).
DEFAULT_ALLOWED_INGRESS_IPS = "172.30.32.2"
ALLOWED_CLIENT_NETS = _parse_allowed_clients(
    os.environ.get("ALLOWED_INGRESS_IPS", DEFAULT_ALLOWED_INGRESS_IPS)
)

#: The companion integration: its domain is the discovery service name, the
#: slug (without the repository ID) is the payload's "app".
INTEGRATION_DOMAIN = "linumiq_tunnel"
APP_SLUG = "linumiq_tunnel"
PANEL_PORT = 8099
#: Who may call /integration/...: INTEGRATION_CLIENTS, default Home
#: Assistant Core (172.30.32.1, the gateway address of the Supervisor's
#: network, from which Core on the host network reaches the app). Like
#: ALLOWED_INGRESS_IPS it only exists for running the image outside the
#: Supervisor (E2E harness, smoke test).
INTEGRATION_CLIENTS = integration_api.clients_from_env()


def _load_integration_token() -> str:
    """The integration token (created once in /data/integration_token, mode
    0600). Never crashes the panel: without a token the integration API
    answers 503 and nothing is announced."""
    try:
        return integration_api.load_or_create_token(PATHS.integration_token)
    except OSError as exc:
        LOG.error("Integration API disabled: the token file %s cannot be used (%s).",
                  PATHS.integration_token, cfg.sanitize_text(exc.strerror or exc, 120))
        return ""


#: Never logged, never shown in the panel and in no JSON the panel serves;
#: it leaves the app only in the discovery message to the Supervisor.
INTEGRATION_TOKEN = _load_integration_token()

# Early-feedback copy of the server's built-in reserved names (UX only).
# The server is authoritative: it also checks an admin-managed list and
# answers 400 "'<name>' is reserved", which the panel shows verbatim.
RESERVED_SUBDOMAINS = frozenset(
    {
        "app", "api", "www", "admin", "auth", "mail", "static", "studio",
        "dev", "app-dev", "api-dev", "studio-dev", "mail-dev", "diun",
        "ns", "smtp", "imap", "ftp", "localhost",
    }
)

# Templates / static. Autoescaping is forced on (Starlette enables it too):
# every value rendered by the templates is HTML-escaped, and values embedded
# in JavaScript go through |tojson.
HERE = Path(__file__).parent
templates = Jinja2Templates(directory=str(HERE / "templates"))
templates.env.autoescape = True

# Serialises every state-changing operation (pair, poll, refresh, change,
# unpair) inside the panel; _locked() adds the cross-process state lock that
# the frpc service's renderer takes as well.
_STATE_LOCK = threading.Lock()


@contextmanager
def _locked() -> Iterator[None]:
    with _STATE_LOCK, cfg.state_lock(PATHS):
        yield


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------

class FlashError(Exception):
    """User-facing error rendered as a banner on the dashboard."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class BackendUnavailable(Exception):
    """The LinumIQ backend could not be reached (network/TLS/timeout)."""


# ---------------------------------------------------------------------------
# Helpers - HTTP (stdlib urllib, no extra deps)
# ---------------------------------------------------------------------------

class _RefuseRedirects(HTTPRedirectHandler):
    """Never follow a redirect. urllib would replay the Authorization header
    (device token) to whatever host the Location names; the device API never
    redirects, so a 3xx is reported as an error instead."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        raise HTTPError(req.full_url, code, "redirect refused", headers, fp)


_OPENER = build_opener(_RefuseRedirects())

# Keys of a backend error body that are shown to the user (sanitised).
_ERROR_KEYS = ("error", "message")


def _http_json(
    method: str,
    url: str,
    body: Optional[Dict[str, Any]] = None,
    bearer: Optional[str] = None,
    timeout: int = 15,
) -> Tuple[int, Any]:
    """JSON request. Returns (status, parsed body or text).

    Raises BackendUnavailable on network errors, on redirects and on
    response bodies larger than MAX_RESPONSE_BYTES (error bodies are cut to
    that size instead). Never logs request bodies or headers (they carry
    device codes / tokens); error texts are sanitised with the bearer token
    and every other token the process knows redacted (_known_secrets).
    """
    redact = _known_secrets(bearer)
    host = urlsplit(url).netloc
    data = None
    headers = {
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    if bearer:
        # A token with spaces/controls would end up in an exception message
        # (urllib echoes invalid header values) - refuse it without echoing.
        if cfg.normalize_device_token(bearer) is None:
            LOG.error("Refusing to send a malformed device token (stored state corrupt?).")
            raise BackendUnavailable("The stored device token is malformed. Unpair and pair again.")
        headers["Authorization"] = f"Bearer {bearer}"
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = URLRequest(url, data=data, headers=headers, method=method)
    try:
        with _OPENER.open(req, timeout=timeout) as resp:  # noqa: S310 (https/http only)
            payload = resp.read(MAX_RESPONSE_BYTES + 1)
            code = resp.status
        if len(payload) > MAX_RESPONSE_BYTES:
            LOG.error("HTTP %s %s: response larger than %d bytes - rejected.", method,
                      cfg.sanitize_text(url, 200), MAX_RESPONSE_BYTES)
            raise BackendUnavailable(f"{host} sent an oversized response (more than "
                                     f"{MAX_RESPONSE_BYTES // 1024} KiB); it was rejected.")
        raw = payload.decode("utf-8", errors="replace")
    except HTTPError as exc:
        code = exc.code
        if 300 <= code < 400:
            LOG.error("HTTP %s %s answered %d (redirect) - not followed.", method,
                      cfg.sanitize_text(url, 200), code)
            raise BackendUnavailable(
                f"{host} answered with a redirect (HTTP {code}); redirects are not followed. "
                "Check the app_base option."
            ) from None
        try:
            raw = exc.read(MAX_RESPONSE_BYTES).decode("utf-8", errors="replace")
        except Exception:  # pragma: no cover - defensive
            raw = ""
    except (URLError, OSError, http.client.HTTPException) as exc:
        reason = cfg.sanitize_text(getattr(exc, "reason", exc), 160, redact) or type(exc).__name__
        LOG.error("HTTP %s %s failed: %s", method, cfg.sanitize_text(url, 200), reason)
        raise BackendUnavailable(f"Cannot reach {host}: {reason}") from None
    except ValueError:
        # e.g. an invalid URL or header value; the message may echo it.
        LOG.error("HTTP %s %s failed: invalid request.", method, cfg.sanitize_text(url, 200))
        raise BackendUnavailable(f"Cannot reach {host}: invalid request.") from None
    try:
        return code, json.loads(raw)
    except ValueError:
        return code, raw


def _known_secrets(*extra: Any) -> Tuple[str, ...]:
    """Every token this process knows, for redaction: the tunnel token (in
    the state and in frpc.toml) and the device token (frpclog.known_secrets),
    the device code of a pairing in progress, the integration token, the
    panel's CSRF token, and ``extra`` - a token the caller holds that may
    not be stored yet, or no longer is. Never raises."""
    found: list = [*extra, INTEGRATION_TOKEN, CSRF_TOKEN]
    try:
        found += frpclog.known_secrets(PATHS)
        found.append(cfg.read_json(PATHS.pairing).get("device_code"))
    except Exception:  # pragma: no cover - defensive: redaction must not fail
        pass
    return tuple(dict.fromkeys(s for s in found if isinstance(s, str) and len(s) >= 8))


def _error_text(body: Any, default: str = "unknown error", tokens: Tuple[Any, ...] = ()) -> str:
    """Short, single-line, printable description of a backend error body.

    Every token this process knows (_known_secrets, plus ``tokens``) is
    replaced by ``<redacted>`` before the text is cut to 200 characters, so
    a token the server echoes leaves no part of itself in the panel or the
    log."""
    if isinstance(body, dict):
        raw = next((body[k] for k in _ERROR_KEYS if body.get(k)), default)
    else:
        raw = body or default
    return cfg.sanitize_text(raw, 200, _known_secrets(*tokens)) or default


def _blocking_option_errors() -> list:
    """The option errors that block every backend call (BLOCKING_OPTIONS)."""
    return [OPTION_ERRORS[k] for k in BLOCKING_OPTIONS if k in OPTION_ERRORS]


def _backend_url(path: str) -> str:
    """URL of a device API endpoint; refuses while app_base is invalid."""
    blocking = _blocking_option_errors()
    if blocking:
        raise FlashError(
            "Fix the app configuration first (Configuration tab, then restart "
            "the app): " + " ".join(blocking)
        )
    return f"{APP_BASE}{path}"


# ---------------------------------------------------------------------------
# Helpers - state / frpc
# ---------------------------------------------------------------------------

def _state() -> Dict[str, Any]:
    return cfg.load_state(PATHS)


#: Home Assistant's port from the Supervisor API (local_port while neither
#: local_port nor another local_host is set), cached: the status page polls.
#: A failed lookup is retried sooner than a successful one is refreshed.
HA_PORT_TTL = 300.0
HA_PORT_RETRY = 60.0
_HA_PORT_LOCK = threading.Lock()
_HA_PORT_CACHE: Dict[str, Any] = {"port": None, "expires": 0.0}


def _ha_port() -> Optional[int]:
    """Home Assistant's port as the Supervisor reports it (cached), None
    when the local_port option / another local_host is set or the API is
    unavailable (outside Supervisor: no token, no call)."""
    if not cfg.wants_supervisor_port(OPTIONS):
        return None
    with _HA_PORT_LOCK:
        now = time.monotonic()
        if now >= _HA_PORT_CACHE["expires"]:
            port = cfg.supervisor_core_port()
            _HA_PORT_CACHE.update(port=port, expires=now + (HA_PORT_TTL if port else HA_PORT_RETRY))
        return _HA_PORT_CACHE["port"]


def _settings(state: Optional[Dict[str, Any]] = None) -> cfg.Settings:
    """Effective settings as the renderer computes them (incl. the fallback
    to the last valid CA in /data/frps-ca.pem and Home Assistant's port
    from the Supervisor)."""
    return cfg.effective_settings(OPTIONS, _state() if state is None else state,
                                  cfg.read_ca_file(PATHS), _ha_port())


def _pairing() -> Dict[str, Any]:
    """The pairing in progress (validated again: the file may predate this
    version or have been tampered with); {} when there is none / it is bad."""
    stored = cfg.read_json(PATHS.pairing)
    if not stored:
        return {}
    try:
        return cfg.parse_pairing_response(stored, APP_BASE)
    except cfg.PairingResponseError as exc:
        # Ignored (not deleted here: callers may not hold the lock); the next
        # "Start Pairing" overwrites it.
        LOG.warning("Ignoring the stored pairing session: %s.", exc)
        return {}


def _clear_pairing() -> None:
    try:
        cfg.remove_file(PATHS.pairing)
    except OSError as exc:
        LOG.warning("Failed to remove pairing file: %s", cfg.sanitize_text(exc))


def _render_and_restart(force_restart: bool = False) -> str:
    """Render frpc.toml from the state; restart frpc when it changed.

    Raises cfg.CAUnusableError when no valid frps CA is known although the
    server requires verification: frpc.toml is gone then and frpc is
    restarted into its run script, which refuses to start it (fail closed).
    """
    try:
        result, settings = cfg.render_from_disk(PATHS, OPTIONS, _ha_port())
    except cfg.CAUnusableError as exc:
        LOG.error("%s.", cfg.sanitize_text(exc))
        _restart_frpc()
        raise
    if settings is not None:
        LOG.info("frpc.toml %s: %s", result, settings.describe())
    if result == cfg.RenderResult.RENDERED or force_restart:
        _restart_frpc()
    return result


def _s6_svc(*args: str, timeout: int = 10) -> bool:
    try:
        proc = subprocess.run(
            ["s6-svc", *args, FRPC_SERVICE],
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout,
        )
    except Exception as exc:  # pragma: no cover - only outside the image
        LOG.warning("s6-svc %s frpc failed: %s", " ".join(args), cfg.sanitize_text(exc))
        return False
    if proc.returncode != 0:
        LOG.warning("s6-svc %s frpc exited %d.", " ".join(args), proc.returncode)
        return False
    return True


def _restart_frpc() -> None:
    """Tell s6 to (re)start frpc; its run script re-renders frpc.toml and
    starts frpc only from a valid pairing. ``-u`` also brings the service
    back if an earlier unpair left it down."""
    if _s6_svc("-r", "-u"):
        LOG.info("frpc restart triggered via s6-svc -r -u")


def _stop_frpc() -> bool:
    """Take the frpc service down and wait (max 10 s) until it is down."""
    return _s6_svc("-wd", "-T", "10000", "-d", timeout=15)


def _start_frpc_service() -> None:
    """Bring the frpc service back up (its run script then waits for a
    pairing when there is none)."""
    _s6_svc("-u")


def _frpc_status() -> str:
    """'running' only when the s6 service is up AND its process is frpc
    (the run script is a wait loop while unpaired). Reported regardless of
    the pairing state, so a stray frpc would be visible."""
    try:
        proc = subprocess.run(
            ["s6-svstat", "-o", "up,pid", FRPC_SERVICE],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
        )
        fields = proc.stdout.split()
        if proc.returncode != 0 or len(fields) < 2:
            return "unknown"
        if fields[0] != "true":
            return "stopped"
        comm = Path(f"/proc/{int(fields[1])}/comm").read_text().strip()
        return "running" if comm == "frpc" else "waiting"
    except Exception:
        return "unknown"


def _apply_tunnel(state: Dict[str, Any], body: Any) -> Dict[str, Any]:
    """Merge + persist a tunnel response. Raises cfg.TunnelResponseError."""
    new_state, warnings = cfg.apply_tunnel_response(state, body)
    for warning in warnings:
        LOG.warning("%s", cfg.sanitize_text(warning))
    cfg.write_json(PATHS.state, new_state)
    return new_state


def _fetch_tunnel(device_token: str) -> Tuple[str, str]:
    """GET /api/device/tunnel and apply it.

    Returns (outcome, message) with outcome one of: "updated", "unchanged",
    "blocked" (state updated, but no valid frps CA: frpc is not started),
    "no_tunnel", "unauthorized", "error". Caller must hold _locked().
    """
    code, body = _http_json("GET", _backend_url("/api/device/tunnel"), bearer=device_token)
    if code == 200:
        try:
            _apply_tunnel(_state(), body)
        except cfg.TunnelResponseError as exc:
            LOG.error("Tunnel response rejected: %s", exc)
            return "error", str(exc)
        try:
            result = _render_and_restart()
        except cfg.CAUnusableError:
            return "blocked", BLOCKED_MESSAGE
        return ("updated" if result == cfg.RenderResult.RENDERED else "unchanged"), ""
    if code == 404:
        return "no_tunnel", "Device approved but no tunnel exists yet. Choose a subdomain."
    if code == 401:
        return "unauthorized", (
            "The backend no longer accepts this device (revoked?). "
            "Unpair and pair again."
        )
    msg = _error_text(body, tokens=(device_token,))
    LOG.warning("Tunnel fetch failed (%d): %s", code, msg)
    return "error", f"Tunnel fetch failed: {msg}"


BLOCKED_MESSAGE = (
    "frpc is not started: no valid certificate authority (CA) of the tunnel server is known "
    "although the LinumIQ server requires a verified connection. The app never falls back "
    "to an unverified connection; click 'Refresh tunnel config' to fetch the current CA."
)

#: What the background refresh did last (shown in the panel / status API).
_AUTO_REFRESH_STATUS: Dict[str, Any] = {}


class AutoRefresh:
    """Schedule of the background tunnel refresh (monotonic seconds)."""

    def __init__(self, now: float, rng: random.Random) -> None:
        self.rng = rng
        self.next_periodic = now  # the first run is the start-up refresh
        self.first = True
        self.backoff = LOGIN_FAILURE_BACKOFF[0]
        # The start-up refresh covers the first backoff interval as well.
        self.next_failure_refresh = now + self.backoff

    def due(self, now: float, login_failures: int) -> Optional[str]:
        """The reason a refresh is due now ("startup", "periodic",
        "login-failures"), else None."""
        if now >= self.next_periodic:
            return "startup" if self.first else "periodic"
        if login_failures >= LOGIN_FAILURE_THRESHOLD and now >= self.next_failure_refresh:
            return "login-failures"
        return None

    def logged_in(self) -> None:
        """frpc logged in with the current configuration: reset the backoff."""
        self.backoff = LOGIN_FAILURE_BACKOFF[0]

    def done(self, reason: str, now: float, outcome: str) -> None:
        self.first = False
        if reason == "login-failures":
            self.next_failure_refresh = now + self.backoff
            self.backoff = min(self.backoff * 2, LOGIN_FAILURE_BACKOFF[1])
        if outcome == "error":  # backend unreachable etc.: retry sooner
            self.next_periodic = now + AUTO_REFRESH_RETRY
        else:
            self.next_periodic = now + self.rng.uniform(*AUTO_REFRESH_INTERVAL)


def _auto_refresh(reason: str) -> Tuple[str, str]:
    """Re-fetch and apply the tunnel configuration exactly like the
    "Refresh tunnel config" button. Never raises; returns (outcome, message)
    as _fetch_tunnel, or "skipped" without a device token."""
    try:
        with _locked():
            state = _state()
            device_token = state.get("device_token")
            if not device_token:
                return "skipped", "not paired"
            outcome, message = _fetch_tunnel(device_token)
    except FlashError as exc:
        outcome, message = "error", exc.message
    except BackendUnavailable as exc:
        outcome, message = "error", cfg.sanitize_text(exc)
    except Exception as exc:  # pragma: no cover - never crash the panel
        outcome, message = "error", cfg.sanitize_text(exc) or type(exc).__name__
    if outcome in ("updated", "unchanged"):
        LOG.info("Automatic tunnel refresh (%s): %s", reason, outcome)
    else:
        LOG.warning("Automatic tunnel refresh (%s): %s - %s", reason, outcome, cfg.sanitize_text(message))
    return outcome, message


def _frpc_login(status: Dict[str, Any], fingerprint: Optional[str],
                secrets: Tuple[Any, ...] = ()) -> Dict[str, Any]:
    """frpc's login state with the CURRENT configuration, from the log
    watcher's status (ignored unless its fingerprint is that of the current
    frpc.toml + CA). ``state``: "ok" (logged in), "failed" (logins reached the
    server and failed since the last success: TLS verification,
    authentication), "unreachable" (network errors only), "pending" or
    "unknown". ``verified``: frpc has logged in with this configuration and
    no login failed since. ``last_error`` (the panel's banners only) has the
    ``secrets`` redacted BEFORE it is cut to 160 characters - in one
    ``sanitize_text`` call, so no part of a token survives the cut (the
    watcher already redacts the tunnel token before its own cut)."""
    def count(value: Any) -> int:
        return value if isinstance(value, int) and not isinstance(value, bool) and value > 0 else 0

    if not fingerprint or not status or status.get("fingerprint") != fingerprint:
        return {"state": "unknown", "verified": False, "login_failures": 0, "last_error": "",
                "logged_in_at": ""}
    failures = count(status.get("login_failures"))
    network = count(status.get("network_failures"))
    logged_in_at = status.get("logged_in_at")
    if not isinstance(logged_in_at, (int, float)) or isinstance(logged_in_at, bool):
        logged_in_at = None
    # A successful login resets both counters, so they tell the state even
    # while frpc is between two attempts ("connecting").
    if status.get("state") == "connected":
        state = "ok"
    elif failures:
        state = "failed"
    elif network:
        state = "unreachable"
    else:
        state = "ok" if logged_in_at else "pending"
    return {
        "state": state,
        "verified": logged_in_at is not None and not failures,
        "login_failures": failures,
        "last_error": cfg.sanitize_text(status.get("last_error") or "", 160, secrets),
        "logged_in_at": (time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(logged_in_at))
                         if logged_in_at is not None else ""),
    }


def _current_login(secrets: Tuple[Any, ...] = ()) -> Dict[str, Any]:
    return _frpc_login(frpclog.read_status(FRPC_STATUS), cfg.config_fingerprint(PATHS), secrets)


def _auto_refresh_tick(schedule: AutoRefresh, now: float) -> Optional[str]:
    """One iteration of the background thread; returns the outcome of a
    refresh it ran, else None."""
    login = _current_login()
    if login["state"] == "ok":
        schedule.logged_in()
    reason = schedule.due(now, login["login_failures"])
    if reason is None:
        return None
    outcome, message = _auto_refresh(reason)
    schedule.done(reason, now, outcome)
    _AUTO_REFRESH_STATUS.update(at=cfg.utc_now(), reason=reason, outcome=outcome,
                                message=cfg.sanitize_text(message, 200))
    return outcome


def _auto_refresh_loop(stop: threading.Event) -> None:
    schedule = AutoRefresh(time.monotonic(), random.SystemRandom())
    while True:
        try:
            _auto_refresh_tick(schedule, time.monotonic())
        except Exception as exc:  # pragma: no cover - never let the thread die
            LOG.warning("Automatic tunnel refresh failed: %s", cfg.sanitize_text(exc))
        if stop.wait(AUTO_REFRESH_TICK):
            return


# ---------------------------------------------------------------------------
# Helpers - validation
# ---------------------------------------------------------------------------

def _validate_subdomain(subdomain: str) -> str:
    """Normalise and validate a user-entered subdomain (UX pre-check; the
    backend is authoritative). Raises FlashError."""
    subdomain = (subdomain or "").strip().lower()
    if not subdomain:
        raise FlashError("Subdomain is required.")
    if not cfg.normalize_subdomain(subdomain) or not 3 <= len(subdomain) <= 32:
        raise FlashError(
            "Subdomain must be 3-32 characters: lowercase a-z, 0-9 "
            "and '-', not starting or ending with '-'."
        )
    if subdomain in RESERVED_SUBDOMAINS:
        raise FlashError(f"'{subdomain}' is reserved and cannot be used.")
    return subdomain


# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------

def _client_allowed(host: str) -> bool:
    if "%" in host:  # scoped IPv6 (zone ID) - never an ingress client
        return False
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        return False
    return any(addr in net for net in ALLOWED_CLIENT_NETS)


#: Methods that never change state (no CSRF check).
SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})

#: Synchronizer token (CSRF) of this panel process: a new random value at
#: every start (the panel restarts with the app). The dashboard embeds it
#: in every form (field ``_csrf``) and the pairing page's poll script sends it
#: as the ``X-CSRF-Token`` header. It is never logged and is part of no other
#: response (not /api/status, not a redirect, not a static file).
CSRF_TOKEN = secrets.token_urlsafe(32)
CSRF_FIELD = "_csrf"
CSRF_HEADER = "x-csrf-token"
#: The only body type the guard looks into for the form token (the panel's
#: forms are plain HTML forms), and the most it reads: the panel's forms send
#: less than 200 bytes. The body is read only when neither the browser's
#: headers nor X-CSRF-Token passed; a larger one is then refused.
CSRF_FORM_TYPE = "application/x-www-form-urlencoded"
CSRF_MAX_BODY = 64 * 1024
#: Answer to a refused state-changing request. A page rendered before the
#: last app restart posts an outdated token, hence the hint.
CROSS_SITE_TEXT = "Forbidden: cross-site request. Reload the panel and try again."


def _origin_netloc(raw: Optional[str]) -> Optional[str]:
    """``host[:port]`` of an http(s) ``Origin`` header, lower-case; None
    when it is absent, ``null`` or anything else."""
    origin = (raw or "").strip()
    if not origin or origin == "null":
        return None
    try:
        parts = urlsplit(origin)
    except ValueError:
        return None
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return None
    return parts.netloc.lower()


def _request_hosts(headers: Headers) -> set:
    """The hosts this request was addressed to: ``Host`` and the first
    ``X-Forwarded-Host`` (lower-case, empty values dropped)."""
    hosts = {
        (headers.get("host") or "").strip().lower(),
        (headers.get("x-forwarded-host") or "").split(",")[0].strip().lower(),
    }
    hosts.discard("")
    return hosts


def _same_origin(headers: Headers) -> bool:
    """The browser's own verdict that a request comes from the panel's
    origin (rules 1 and 2 of the CSRF check, see IngressGuard).

    ``Sec-Fetch-Site`` (a forbidden header page scripts cannot set) is
    decisive when present: it must be ``same-origin``; ``cross-site``,
    ``same-site`` or ``none`` is not overridden by an ``Origin``. Without it,
    an http(s) ``Origin`` must name the requested host: ``Host`` or the first
    ``X-Forwarded-Host`` (Home Assistant's ingress proxy sets it from the
    browser's Host unless a reverse proxy in front of Home Assistant already
    did, so a proxy that rewrites Host is covered; a cross-site form cannot
    set the header and a cross-site fetch() with it fails the CORS
    preflight). ``Origin: null`` or no Origin is no verdict.
    """
    site = headers.get("sec-fetch-site")
    if site is not None:
        return site.strip().lower() == "same-origin"
    origin = _origin_netloc(headers.get("origin"))
    return origin is not None and origin in _request_hosts(headers)


def _token_state(value: Optional[str]) -> str:
    """"ok", "wrong" or "absent" for a submitted CSRF token (constant-time
    comparison)."""
    if not value:
        return "absent"
    ok = hmac.compare_digest(value.encode("utf-8", "replace"), CSRF_TOKEN.encode("ascii"))
    return "ok" if ok else "wrong"


async def _read_form_token(headers: Headers, receive) -> Tuple[str, Optional[bytes]]:
    """Look for the form token (field ``_csrf``) in a urlencoded body of at
    most CSRF_MAX_BODY bytes.

    Returns ``(state, body)``: state as _token_state or "too-large"; body is
    the complete body when it was read (the caller replays it to the
    application), else None.
    """
    content_type = (headers.get("content-type") or "").split(";")[0].strip().lower()
    if content_type != CSRF_FORM_TYPE:
        return "absent", None
    try:
        declared = int(headers.get("content-length") or 0)
    except ValueError:
        declared = 0
    if declared > CSRF_MAX_BODY:
        return "too-large", None
    chunks, size = [], 0
    while True:
        message = await receive()
        if message["type"] != "http.request":  # the client went away
            return "absent", None
        chunk = message.get("body", b"")
        size += len(chunk)
        if size > CSRF_MAX_BODY:
            return "too-large", None
        chunks.append(chunk)
        if not message.get("more_body", False):
            break
    body = b"".join(chunks)
    try:
        fields = parse_qs(body.decode("latin-1"), keep_blank_values=True, max_num_fields=32)
    except ValueError:  # too many fields
        return "absent", body
    return _token_state((fields.get(CSRF_FIELD) or [""])[0]), body


def _replay_body(body: bytes, receive):
    """An ASGI ``receive`` that hands out the already read body first."""
    pending = [{"type": "http.request", "body": body, "more_body": False}]

    async def replay():
        if pending:
            return pending.pop()
        return await receive()

    return replay


def _csrf_signals(headers: Headers, token: str) -> str:
    """One log line naming what a refused request carried (sanitised; never
    a token value), so a report pinpoints which signal was missing."""
    def show(name: str, limit: int = 100) -> str:
        raw = headers.get(name)
        if raw is None:
            return "absent"
        return cfg.sanitize_text(raw, limit).replace(" ", "%20") or "empty"

    return (f"sec-fetch-site={show('sec-fetch-site', 20)} origin={show('origin')} "
            f"host={show('host')} x-forwarded-host={show('x-forwarded-host')} "
            f"x-forwarded-proto={show('x-forwarded-proto', 10)} token={token}")


class IngressGuard:
    """Pure ASGI middleware in front of everything (incl. static files).

    1. Only clients in ``ALLOWED_INGRESS_IPS`` (the Supervisor ingress proxy
       + loopback) are served - decided from the TCP peer in ``scope``, never
       from ``Host``/``X-Forwarded-*`` headers, and with no path exemptions
       (Starlette rebuilds ``request.url`` from the ``Host`` header, so a
       path check on it can be fooled: GHSA-86qp-5c8j-p5mr). Websockets are
       refused.
    2. CSRF: every state-changing request (any method but GET/HEAD/OPTIONS)
       passes with ONE of
       a. ``Sec-Fetch-Site: same-origin``;
       b. no ``Sec-Fetch-Site`` and an ``Origin`` naming ``Host`` or the first
          ``X-Forwarded-Host`` (``_same_origin``);
       c. this process's CSRF token: header ``X-CSRF-Token`` or form field
          ``_csrf`` of a urlencoded body (read here, at most CSRF_MAX_BODY
          bytes, and replayed to the application).
       Anything else gets 403 ``CROSS_SITE_TEXT`` ("Forbidden: cross-site
       request. ...") and one log line with the signals seen
       (``_csrf_signals``).

       Why the token: Home Assistant answers every request, the ingress panel
       included, with ``Referrer-Policy: no-referrer``, under which browsers
       send ``Origin: null`` with a form POST; and over plain http:// (a LAN
       address) browsers send no Fetch Metadata at all. A form POST from the
       panel then carries neither signal (2.2.0-2.4.0 refused it: "Rejecting
       cross-site POST //pair/start"). The token is accepted even when
       ``Sec-Fetch-Site`` says ``cross-site``: a cross-site page cannot read
       it (same-origin policy: it is only in the panel's HTML, which another
       origin cannot fetch or read from a frame), so a correct token proves
       by itself that the request was built from the panel page. That also
       covers a sandboxed (opaque-origin) iframe, should Home Assistant ever
       use one.
    3. Repeated leading slashes are collapsed: Home Assistant's ingress
       proxy can forward ``GET //`` for the iframe root.

    The companion integration's API is a separate branch, decided FIRST and
    on the path after step 3 - exactly the path the router sees ("normalise
    first, then decide", DESIGN 7.2: otherwise ``GET //integration/v1/status``
    from the ingress proxy would pass as a panel path and reach the status
    handler). A path that is ``/integration`` or below ``/integration/`` is
    decided by ``integration_api.check`` alone (peer in
    ``INTEGRATION_CLIENTS``, bearer token, known path, GET/HEAD) and never
    reaches rules 1 and 2; every other path goes through rules 1 and 2
    exactly as before, and rule 1 also refuses every peer in
    ``INTEGRATION_CLIENTS`` (even one that is in ``ALLOWED_INGRESS_IPS``
    too). So the ingress proxy cannot reach the integration API and the
    integration's peer cannot reach the panel. The guard marks each
    request it passes on (``integration_api.mark``: True only after the
    check allowed it) and the status handler answers only a marked request
    (``integration_api.passed_check``), the second lock.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)  # lifespan
            return
        # The path as received, for the panel's log lines (unchanged).
        path = scope.get("path", "")
        scope = integration_api.normalize_scope(scope)
        if integration_api.is_integration_path(scope.get("path", "")):
            decision = integration_api.check(scope, INTEGRATION_TOKEN, INTEGRATION_CLIENTS)
            if not decision.allowed:
                await integration_api.refuse(scope, send, decision, LOG)
                return
            await self.app(integration_api.mark(scope, True), receive, send)
            return
        client = scope.get("client") or ("", 0)
        # The integration's peer never reaches the panel - also when an
        # address is in both lists (V-sec F3): the guard itself keeps them
        # apart, not only the disjoint defaults.
        if (not _client_allowed(str(client[0] or ""))
                or integration_api.peer_allowed(scope, INTEGRATION_CLIENTS)):
            LOG.warning("Rejecting request from %s for %s", cfg.sanitize_text(client[0], 64),
                        cfg.sanitize_text(path, 120))
            await self._deny(scope, receive, send,
                             "Forbidden: frp-mgr is only reachable via Home Assistant ingress.")
            return
        if scope["type"] != "http":
            await self._deny(scope, receive, send, "Forbidden.")
            return
        if scope.get("method", "GET") not in SAFE_METHODS:
            receive, signals = await self._csrf_check(scope, receive)
            if signals is not None:
                LOG.warning("Rejecting cross-site %s %s: %s",
                            cfg.sanitize_text(scope.get("method"), 10), cfg.sanitize_text(path, 120),
                            signals)
                await self._deny(scope, receive, send, CROSS_SITE_TEXT)
                return
        await self.app(integration_api.mark(scope, False), receive, send)

    @staticmethod
    async def _csrf_check(scope, receive):
        """Rule 2. Returns ``(receive, None)`` when the request passes, else
        ``(receive, signals)``; ``receive`` replays the body if it was read."""
        headers = Headers(scope=scope)
        if _same_origin(headers):
            return receive, None
        header_token = _token_state(headers.get(CSRF_HEADER))
        if header_token == "ok":
            return receive, None
        form_token, body = await _read_form_token(headers, receive)
        if body is not None:
            receive = _replay_body(body, receive)
        if form_token == "ok":
            return receive, None
        return receive, _csrf_signals(headers, header_token if header_token != "absent" else form_token)

    @staticmethod
    async def _deny(scope, receive, send, text: str) -> None:
        if scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": 1008})
            return
        await PlainTextResponse(text, status_code=status.HTTP_403_FORBIDDEN)(scope, receive, send)


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------

@asynccontextmanager
async def _lifespan(_app: Starlette):
    LOG.info(
        "frp-mgr starting: app_base=%s (from %s), %s",
        APP_BASE,
        _BASE.sources.get("app_base"),
        _settings().describe(),
    )
    stop = threading.Event()
    threading.Thread(target=_auto_refresh_loop, args=(stop,), name="auto-refresh", daemon=True).start()
    # Background thread: waits until the port accepts connections, then
    # announces host, port and token to the Supervisor (does nothing without
    # SUPERVISOR_TOKEN or without a token; never logs either token).
    integration_api.start_announcer(INTEGRATION_DOMAIN, INTEGRATION_TOKEN, PANEL_PORT,
                                    stop=stop, logger=LOG)
    try:
        yield
    finally:
        stop.set()


async def _flash_error_handler(request: Request, exc: Exception) -> Response:
    """Convert a FlashError into a 303 redirect with a banner."""
    assert isinstance(exc, FlashError)
    return _redirect_home(request, error=exc.message)


async def _backend_error_handler(request: Request, exc: Exception) -> Response:
    return _redirect_home(request, error=cfg.sanitize_text(exc, 300))


# What Supervisor sends as X-Ingress-Path: /api/hassio_ingress/<token>.
# Anything else (e.g. "//evil.example" - a scheme-relative URL - or dot
# segments) is ignored.
_INGRESS_PATH_RE = re.compile(r"(?:/(?!\.\.?(?:/|$))[A-Za-z0-9._~-]+)+")


def _ingress_prefix(request: Request) -> str:
    raw = request.headers.get("X-Ingress-Path", "").rstrip("/")
    if not raw:
        return ""
    if _INGRESS_PATH_RE.fullmatch(raw):
        return raw
    LOG.warning("Ignoring an invalid X-Ingress-Path header.")
    return ""


def _redirect_home(
    request: Request,
    *,
    error: Optional[str] = None,
    ok: Optional[str] = None,
) -> RedirectResponse:
    """Redirect back to the dashboard, staying inside the ingress iframe."""
    ingress_prefix = _ingress_prefix(request)
    params: Dict[str, str] = {}
    if error:
        params["error"] = cfg.sanitize_text(error, 300)
    if ok:
        params["ok"] = cfg.sanitize_text(ok, 300)
    qs = "?" + urlencode(params) if params else ""
    return RedirectResponse(url=f"{ingress_prefix}/{qs}", status_code=status.HTTP_303_SEE_OTHER)


#: Start of the panel's banners about frpc's login.
LOGIN_FAILED_TEXT = "frpc could not log in to the tunnel server"
UNREACHABLE_TEXT = "frpc cannot reach the tunnel server"


#: The conditions of the red TLS banners (``_tls_error_kinds``).
TLS_FAIL_CLOSED = "fail_closed"
TLS_CA_DEAD = "ca_dead"
TLS_LOGIN_FAILED = "login_failed"


def _tls_error_kinds(mode: str, ca: list, login_state: str) -> list:
    """The conditions behind the panel's red TLS banners, in their order:
    fail closed (no valid CA although one is required), a pinned CA whose
    every certificate has expired or is not yet valid, failed logins with the
    pinned CA. ``_tls_banners`` builds its errors from exactly these, and the
    status document maps each to a fixed sentence."""
    kinds = []
    if mode == cfg.TLS_BLOCKED:
        kinds.append(TLS_FAIL_CLOSED)
    if mode == cfg.TLS_VERIFIED:
        if ca and all(entry["expired"] or entry["not_yet_valid"] for entry in ca):
            kinds.append(TLS_CA_DEAD)
        if login_state == "failed":
            kinds.append(TLS_LOGIN_FAILED)
    return kinds


def _tls_banners(settings: cfg.Settings, state: Dict[str, Any], ca: list,
                 login: Dict[str, Any]) -> Tuple[list, list]:
    """User-facing ``(errors, warnings)`` about the frps server verification
    (errors: red - the tunnel is down or not verified although it must be;
    one per ``_tls_error_kinds`` condition)."""
    errors: list = []
    warnings: list = []
    mode = settings.tls_mode
    kinds = _tls_error_kinds(mode, ca, login["state"])
    if TLS_FAIL_CLOSED in kinds:
        errors.append(BLOCKED_MESSAGE + (
            " The pinned CA no longer passes validation." if settings.ca_problem == cfg.CA_INVALID
            else " The server sent an invalid CA."))
    elif mode == cfg.TLS_UNVERIFIED:
        warnings.append(
            "The LinumIQ server did not provide the certificate authority of the tunnel "
            "server, so frpc cannot verify the server it connects to: the connection is "
            "encrypted but not protected against an active man in the middle. Click "
            "'Refresh tunnel config' after the server has been updated."
        )
    elif mode == cfg.TLS_DISABLED:
        warnings.append(
            "Server certificate verification is turned off (app option verify_server: "
            "false). The connection is encrypted but the tunnel server is not authenticated."
        )
    if settings.ca_problem == cfg.CA_FALLBACK and mode == cfg.TLS_VERIFIED:
        warnings.append(
            "The certificate authority stored in the pairing state failed validation; frpc keeps "
            "verifying the tunnel server against the last valid one (/data/frps-ca.pem). Click "
            "'Refresh tunnel config' to fetch the current one."
        )
    note = state.get("server_ca_note")
    if note == "missing" and mode == cfg.TLS_VERIFIED:
        warnings.append(
            "The LinumIQ server no longer sends the tunnel server's certificate authority. "
            "The app keeps verifying against the last known one; if frpc cannot connect "
            "('certificate verify failed'), see the app documentation."
        )
    elif note == "invalid" and mode != cfg.TLS_BLOCKED:
        warnings.append(
            "The LinumIQ server sent an invalid certificate authority for the tunnel server; "
            "it was ignored"
            + (" and the last known one stays pinned." if mode == cfg.TLS_VERIFIED else ".")
        )
    elif note == "expired":
        warnings.append(
            "The LinumIQ server sent a certificate authority for the tunnel server that is "
            "expired or not yet valid; it was ignored and the last known one stays pinned."
        )
    if mode == cfg.TLS_VERIFIED:
        if any(entry["expired"] for entry in ca) or any(entry["not_yet_valid"] for entry in ca):
            dead = TLS_CA_DEAD in kinds
            (errors if dead else warnings).append(
                "The pinned certificate authority of the tunnel server "
                + ("has expired or is not yet valid; frpc cannot log in." if dead
                   else "contains a certificate that has expired or is not yet valid.")
                + " The app re-fetches the configuration automatically after repeated login "
                "failures; click 'Refresh tunnel config' to fetch the current one now."
            )
        if TLS_LOGIN_FAILED in kinds:
            errors.append(
                LOGIN_FAILED_TEXT + " with the pinned certificate authority"
                + (f" ({login['last_error']})" if login["last_error"] else "")
                + ". If the LinumIQ server rotated it, 'Refresh tunnel config' fetches the new one "
                "(the app also does this automatically after repeated failures)."
            )
    if login["state"] == "failed" and mode != cfg.TLS_VERIFIED:
        warnings.append(
            LOGIN_FAILED_TEXT
            + (f" ({login['last_error']})" if login["last_error"] else "") + "."
        )
    elif login["state"] == "unreachable":
        warnings.append(
            UNREACHABLE_TEXT
            + (f" ({login['last_error']})" if login["last_error"] else "")
            + "; it keeps retrying."
        )
    return errors, warnings


def _view_model() -> Dict[str, Any]:
    """Everything the UI / status endpoint shows. Contains NO secrets; every
    pairing value was validated by cfg.parse_pairing_response."""
    state = _state()
    paired = cfg.is_paired(state)
    pairing = _pairing() if not paired else {}
    settings = _settings(state)
    subdomain = state.get("subdomain", "") if paired else ""
    public_host = cfg.public_hostname(settings, subdomain) if subdomain else ""
    pinned = settings.tls_mode == cfg.TLS_VERIFIED
    ca = cfg.describe_ca(settings.ca_pem) if pinned else []
    has_device = bool(state.get("device_token"))
    # Never echo a token, should frps or frpc ever put one into an error
    # (redacted before the text is cut: _frpc_login).
    login = (_current_login((state.get("token"), state.get("device_token"))) if paired
             else _frpc_login({}, None))
    # "verified" only once frpc has logged in with exactly this pinned CA.
    verified = pinned and login["verified"]
    tls_errors, tls_warnings = _tls_banners(settings, state, ca, login) if paired else ([], [])
    return {
        "paired": paired,
        "approved_no_tunnel": bool(state.get("device_token")) and not paired,
        "pairing_active": bool(pairing),
        "user_code": pairing.get("user_code") or "",
        "verification_uri_complete": (
            pairing.get("verification_uri_complete") or pairing.get("verification_uri") or ""
        ),
        "interval": int(pairing.get("interval") or cfg.DEFAULT_POLL_INTERVAL),
        "subdomain": subdomain,
        "public_url": f"https://{public_host}" if public_host else "",
        "frpc_status": _frpc_status(),
        "option_errors": list(OPTION_ERRORS.values()),
        "server_addr": settings.server_addr,
        "server_port": settings.server_port,
        "domain_base": settings.domain_base,
        "sources": dict(settings.sources),
        "tls": True,
        "tls_mode": settings.tls_mode,
        "tls_verified": verified,
        "tls_login": login["state"],
        "frpc_logged_in_at": login["logged_in_at"],
        "server_name": settings.server_name if pinned else "",
        "server_ca": ca,
        "tls_errors": tls_errors,
        "tls_warnings": tls_warnings,
        "auto_refresh": dict(_AUTO_REFRESH_STATUS),
        "account_email_masked": (
            cfg.normalize_masked_email(state.get("account_email_masked")) or "" if has_device else ""
        ),
        "local_host": settings.local_host,
        "local_port": settings.local_port,
        "app_base": settings.app_base,
        "app_host": urlsplit(settings.app_base).netloc,
        "updated_at": state.get("updated_at", ""),
    }


# ---------------------------------------------------------------------------
# Routes - read-only
# ---------------------------------------------------------------------------

def index(request: Request) -> Response:
    ctx = _view_model()
    # Query parameters are attacker-controllable text: sanitised + escaped.
    ctx["flash_error"] = cfg.sanitize_text(request.query_params.get("error") or "", 300) or None
    ctx["flash_ok"] = cfg.sanitize_text(request.query_params.get("ok") or "", 300) or None
    # The CSRF token goes into this page only (its forms and the poll
    # script) - never into _view_model(), so /api/status does not carry it.
    ctx["csrf_token"] = CSRF_TOKEN
    response = templates.TemplateResponse(request, "index.html", ctx)
    # The page carries this process's token: no stored copy (HTTP cache,
    # back/forward) with an outdated one after an app restart.
    response.headers["Cache-Control"] = "no-store"
    return response


def api_status() -> Dict[str, Any]:
    """Machine-readable panel state (used by the E2E harness). No secrets."""
    return _view_model()


# ---------------------------------------------------------------------------
# Companion integration: status document (DESIGN 7.2)
# ---------------------------------------------------------------------------

#: The values of ``state``, in the order they are tested (first match wins).
INTEGRATION_STATES = (
    "blocked", "unpaired", "pairing", "no_tunnel", "stopped",
    "login_failed", "unreachable", "connecting", "connected",
)
# The texts of the status document's ``messages`` (V-sec F1): FIXED
# sentences only, one per condition, never text from frpc or the tunnel
# server, never an option value, URL, address or fingerprint. The document
# reaches every user of the Home Assistant installation (the integration's
# entity attributes); the panel, which keeps its detailed banners, only
# administrators. STATUS_MESSAGES is the complete set; integration_status()
# drops anything else.
STATUS_BLOCKED_TEXT = (
    "The app cannot pair: its configuration is invalid. Fix it in the app's Configuration tab "
    "and restart the app."
)
OPTION_ERRORS_TEXT = (
    "Invalid app configuration: fix it in the app's Configuration tab and restart the app."
)
STATUS_OPTIONS_FILE_TEXT = "The app's options cannot be read; the app uses its built-in defaults."
STATUS_TLS_TEXTS = {
    TLS_FAIL_CLOSED: (
        "frpc is not started: no valid certificate authority of the tunnel server is known, and "
        "the LinumIQ server requires a verified connection."
    ),
    TLS_CA_DEAD: (
        "The pinned certificate authority of the tunnel server has expired or is not yet valid, "
        "so frpc cannot log in."
    ),
    TLS_LOGIN_FAILED: (
        "frpc could not log in to the tunnel server with the pinned certificate authority."
    ),
}
STATUS_LOGIN_FAILED_TEXT = "frpc could not log in to the tunnel server."
STATUS_UNREACHABLE_TEXT = "frpc cannot reach the tunnel server; it keeps retrying."
STRAY_FRPC_TEXT = "frpc is running although this device is not paired. Restart the app to stop it."
STATUS_DETAILS_TEXT = "Open the LinumIQ Tunnel app's panel in Home Assistant for the details."


def _status_option_text(key: str) -> Optional[str]:
    """The fixed sentence for an invalid option: its name (one of the app's
    own option names, config.OPTION_HINTS) and what is expected - never its
    value. None for a key that is neither an option nor ``options.json``."""
    if key == "options.json":
        return STATUS_OPTIONS_FILE_TEXT
    if key in cfg.OPTION_HINTS:
        return f"The option {key} is invalid (expected {cfg.OPTION_HINTS[key]})."
    return None


#: Every text the status document can carry in ``messages``.
STATUS_MESSAGES = frozenset(
    [STATUS_BLOCKED_TEXT, OPTION_ERRORS_TEXT, STATUS_OPTIONS_FILE_TEXT, STATUS_LOGIN_FAILED_TEXT,
     STATUS_UNREACHABLE_TEXT, STRAY_FRPC_TEXT, STATUS_DETAILS_TEXT, *STATUS_TLS_TEXTS.values()]
    + [_status_option_text(key) for key in cfg.OPTION_HINTS]
)


def _integration_state(vm: Dict[str, Any]) -> str:
    """``state`` of the status document from the panel's view model.

    Not paired: ``blocked`` while an option error blocks every call to the
    LinumIQ server (``BLOCKING_OPTIONS``: no pairing is possible), else
    ``no_tunnel`` (device approved, no tunnel yet), ``pairing`` (a code is
    shown) or ``unpaired``. Paired: ``stopped`` unless frpc itself runs
    (s6 says up and the process is frpc; "waiting" covers the fail-closed
    TLS case, "unknown" an s6 status that cannot be read), then frpc's login
    with the current configuration as the panel shows it (``tls_login``):
    failed -> ``login_failed``, unreachable -> ``unreachable``, ok ->
    ``connected``, pending/unknown -> ``connecting``. A paired app keeps
    running frpc from its stored state even with an invalid app_base, so
    option errors make it ``problem``, not ``blocked``."""
    if not vm["paired"]:
        if _blocking_option_errors():
            return "blocked"
        if vm["approved_no_tunnel"]:
            return "no_tunnel"
        return "pairing" if vm["pairing_active"] else "unpaired"
    if vm["frpc_status"] != "running":
        return "stopped"
    return {"failed": "login_failed", "unreachable": "unreachable", "ok": "connected"}.get(
        vm["tls_login"], "connecting")


def _status_address(vm: Dict[str, Any]) -> Tuple[Optional[str], Optional[str]]:
    """``(subdomain, public_url)`` of the status document, validated again:
    the subdomain as one DNS label (``normalize_subdomain``), the public URL
    ``https://<subdomain>.<domain_base>`` only when the domain base is a valid
    DNS suffix and the whole name a valid host name; else None. Neither is
    built from app_base (an app_base with credentials cannot reach them)."""
    subdomain = cfg.normalize_subdomain(vm["subdomain"])
    if not subdomain:
        return None, None
    domain_base = cfg.normalize_domain_base(vm["domain_base"])
    host = f"{subdomain}.{domain_base}" if domain_base else ""
    return subdomain, (f"https://{host}" if cfg.is_valid_hostname(host) else None)


def integration_status() -> Dict[str, Any]:
    """The status document for the companion integration (DESIGN 7.2).

    Built from the same view model as the panel, but only from the keys
    below: no token, no device or pairing code, no e-mail address (not even
    the masked one), no option value. ``state`` and ``problem`` follow the
    panel: ``problem`` is true for the states blocked, login_failed and
    unreachable and whenever the panel shows a red banner (TLS error,
    invalid app configuration, a stray frpc). ``messages`` explain the
    problem with FIXED sentences (STATUS_MESSAGES), the state's reason
    first, at most four plus STATUS_DETAILS_TEXT pointing to the panel: no
    text from frpc or the tunnel server and no option value ever gets in,
    because the document reaches every user of the installation (V-sec F1).
    ``subdomain`` and ``public_url`` appear only while paired and only as
    validated values (``_status_address``)."""
    vm = _view_model()
    state = _integration_state(vm)
    paired = bool(vm["paired"])
    tls_kinds = _tls_error_kinds(vm["tls_mode"], vm["server_ca"], vm["tls_login"]) if paired else []
    stray = not paired and vm["frpc_status"] == "running"
    messages: list = []
    if state == "blocked":
        messages.append(STATUS_BLOCKED_TEXT)
        messages += [_status_option_text(key) for key in BLOCKING_OPTIONS if key in OPTION_ERRORS]
    messages += [STATUS_TLS_TEXTS[kind] for kind in tls_kinds]
    if state == "login_failed" and TLS_LOGIN_FAILED not in tls_kinds:
        messages.append(STATUS_LOGIN_FAILED_TEXT)
    elif state == "unreachable":
        messages.append(STATUS_UNREACHABLE_TEXT)
    if stray:
        messages.append(STRAY_FRPC_TEXT)
    if OPTION_ERRORS:
        if state != "blocked":
            messages.append(OPTION_ERRORS_TEXT)
        messages += [_status_option_text(key) for key in OPTION_ERRORS]
    # Fixed sentences only (a second lock: anything else is dropped).
    messages = [text for text in dict.fromkeys(messages) if text in STATUS_MESSAGES]
    if messages:
        messages = messages[: integration_api.MESSAGES_MAX - 1] + [STATUS_DETAILS_TEXT]
    problem = (state in ("blocked", "login_failed", "unreachable") or bool(vm["tls_errors"])
               or bool(vm["option_errors"]) or stray)
    base = integration_api.base_payload(APP_SLUG, problem, messages)
    subdomain, public_url = _status_address(vm) if paired else (None, None)
    return {
        "api": base["api"],
        "app": base["app"],
        "state": state,
        "paired": paired,
        "connected": state == "connected",
        "subdomain": subdomain,
        "public_url": public_url,
        "tls_verified": bool(vm["tls_verified"]),
        "problem": base["problem"],
        "messages": base["messages"],
    }


# ---------------------------------------------------------------------------
# Routes - pairing flow
# ---------------------------------------------------------------------------

def pair_start(request: Request) -> Response:
    """Initiate device authorization: call /api/device/code, show user_code.

    The response is untrusted input that ends up in the ingress page: it is
    validated completely (cfg.parse_pairing_response) or the pairing is
    rejected. The user code is shown in the page body only: it is a
    short-lived approval credential and must not end up in a URL (browser
    history, access log) or the app log.
    """
    with _locked():
        if cfg.is_paired(_state()):
            raise FlashError("Already paired. Unpair first to re-pair.")

        code, body = _http_json("POST", _backend_url("/api/device/code"), {})
        if code != 200 or not isinstance(body, dict):
            msg = _error_text(body)
            LOG.error("Device code request failed (%d): %s", code, msg)
            raise FlashError(f"Failed to start pairing: {msg}")

        try:
            pairing = cfg.parse_pairing_response(body, APP_BASE)
        except cfg.PairingResponseError as exc:
            LOG.error("Pairing response rejected: %s.", exc)
            _clear_pairing()
            raise FlashError(
                f"Pairing rejected: the server sent an invalid pairing response ({exc}). "
                "Check the app_base option or try again later."
            ) from None

        cfg.write_json(PATHS.pairing, dict(pairing, created_at=cfg.utc_now()))
    LOG.info("Pairing started; the pairing code is shown in the panel.")
    return _redirect_home(request)


def pair_poll() -> Dict[str, Any]:
    """Poll the token endpoint. Called via fetch() from the pairing page.

    Returns JSON {status: pending|slow_down|retry|paired|no_tunnel|expired|error}.
    """
    with _locked():
        pairing = _pairing()
        device_code = pairing.get("device_code")
        if not device_code:
            state = _state()
            if cfg.is_paired(state):
                return {"status": "paired", "subdomain": state.get("subdomain")}
            if state.get("device_token"):
                return {"status": "no_tunnel", "error": "Device approved. Choose a subdomain."}
            return {"status": "error", "error": "No pairing in progress."}

        try:
            code, body = _http_json(
                "POST", _backend_url("/api/device/token"), {"device_code": device_code}
            )
        except BackendUnavailable as exc:
            return {"status": "retry", "error": cfg.sanitize_text(exc)}
        except FlashError as exc:
            return {"status": "error", "error": exc.message}

        if code == 200:
            device_token = body.get("device_token") if isinstance(body, dict) else None
            if not device_token:
                return {"status": "error", "error": "No device_token in response."}
            if cfg.normalize_device_token(device_token) is None:
                # Never stored or sent as a header: it could inject headers.
                _clear_pairing()
                LOG.error("Backend returned a malformed device token (rejected).")
                return {"status": "error", "error": "The server returned an invalid device token."}
            # The device token is minted exactly once: persist it before
            # anything else can fail, so "Refresh" can recover later.
            cfg.write_json(
                PATHS.state,
                {"device_token": device_token, "version": cfg.STATE_VERSION, "paired_at": cfg.utc_now()},
            )
            _clear_pairing()
            LOG.info("Device approved; device token stored (redacted).")
            try:
                outcome, message = _fetch_tunnel(device_token)
            except BackendUnavailable as exc:
                return {"status": "no_tunnel",
                        "error": f"{cfg.sanitize_text(exc)}. Use 'Refresh' to retry."}
            if outcome in ("updated", "unchanged", "blocked"):
                # "blocked": paired, but frpc is not started (no valid CA);
                # the panel page shows why.
                state = _state()
                LOG.info("Pairing complete: subdomain=%s", state.get("subdomain"))
                return {"status": "paired", "subdomain": state.get("subdomain")}
            if outcome == "no_tunnel":
                return {"status": "no_tunnel", "error": message}
            return {"status": "error", "error": message}

        err = _error_text(body, "") if code in (400, 429) else ""
        if code == 429 or err == "slow_down":
            return {"status": "slow_down"}
        if code == 400 and err == "authorization_pending":
            return {"status": "pending"}
        if code == 400 and err in ("expired_token", "invalid_grant", "access_denied"):
            _clear_pairing()
            return {"status": "expired", "error": "Pairing session expired. Please start again."}
        if code == 400:
            _clear_pairing()
            return {"status": "error", "error": err or "Unknown error."}
        msg = _error_text(body)
        LOG.error("Token exchange unexpected status %d: %s", code, msg)
        return {"status": "retry", "error": f"Backend error ({code}): {msg}"}


# ---------------------------------------------------------------------------
# Routes - tunnel management
# ---------------------------------------------------------------------------

def tunnel_refresh(request: Request) -> Response:
    """Re-fetch the tunnel config (subdomain, token, server values) from the
    backend, re-render frpc.toml and restart frpc if anything changed."""
    with _locked():
        device_token = _state().get("device_token")
        if not device_token:
            raise FlashError("Not paired. Start pairing first.")
        outcome, message = _fetch_tunnel(device_token)
    if outcome == "updated":
        return _redirect_home(request, ok="Tunnel configuration updated; frpc restarted.")
    if outcome == "unchanged":
        return _redirect_home(request, ok="Tunnel configuration is up to date.")
    raise FlashError(message)  # incl. "blocked"


def subdomain_change(request: Request, subdomain: str) -> Response:
    """Claim or change the tunnel subdomain (the backend rotates the token)."""
    subdomain = _validate_subdomain(subdomain)
    with _locked():
        state = _state()
        device_token = state.get("device_token")
        if not device_token:
            raise FlashError("Not paired. Start pairing first.")

        code, body = _http_json(
            "POST",
            _backend_url("/api/device/tunnel"),
            {"subdomain": subdomain},
            bearer=device_token,
        )
        if code == 200:
            try:
                new_state = _apply_tunnel(state, body)
            except cfg.TunnelResponseError as exc:
                raise FlashError(str(exc)) from None
            try:
                _render_and_restart(force_restart=True)
            except cfg.CAUnusableError:
                raise FlashError(BLOCKED_MESSAGE) from None
            host = cfg.public_hostname(_settings(new_state), new_state["subdomain"])
            LOG.info("Subdomain changed to %s", new_state["subdomain"])
            return _redirect_home(request, ok=f"Subdomain changed to {host}")

    if code == 409:
        raise FlashError(f"Subdomain '{subdomain}' is already taken. Please choose another.")
    if code == 400:
        # Surface the server's reason verbatim (e.g. "'foo' is reserved").
        raise FlashError(f"The server rejected the subdomain: {_error_text(body, 'invalid subdomain')}")
    if code == 401:
        raise FlashError("The backend no longer accepts this device. Unpair and pair again.")
    msg = _error_text(body)
    LOG.error("Subdomain change failed (%d): %s", code, msg)
    raise FlashError(f"Failed to change subdomain: {msg}")


# ---------------------------------------------------------------------------
# Routes - unpair
# ---------------------------------------------------------------------------

def unpair(request: Request) -> Response:
    """Stop the tunnel, remove all pairing state, revoke the device token.

    Order matters (all under the state lock, which the frpc service's
    renderer also takes): 1. the state file goes first, so any render from
    now on answers "not paired"; 2. frpc is taken down and awaited; 3. only
    then frpc.toml (the old token) and the pinned frps CA are removed and the
    service brought back up into its wait loop; 4. the device token (kept in
    memory) is revoked server-side. A failed revocation is reported - local
    data is gone either way.
    """
    with _locked():
        device_token = _state().get("device_token")
        # Kept in memory, like the device token: the server's answer to the
        # revocation is redacted against them after the files are gone.
        held = _known_secrets()

        try:
            cfg.remove_file(PATHS.state)
        except OSError as exc:
            LOG.error("Unpair: cannot remove the state file: %s", cfg.sanitize_text(exc))
            raise FlashError("Unpair failed: the pairing state could not be removed.") from None
        _clear_pairing()

        stopped = _stop_frpc()
        for leftover in (PATHS.frpc_toml, PATHS.frps_ca):
            try:
                cfg.remove_file(leftover)
            except OSError as exc:
                LOG.error("Unpair: cannot remove %s: %s", leftover.name, cfg.sanitize_text(exc))
        _start_frpc_service()
        if not stopped:
            LOG.warning("Unpair: frpc did not confirm it stopped; it restarts without a pairing.")

        revoke_error = _revoke_device_token(device_token, held) if device_token else None

    if revoke_error:
        LOG.warning("Device unpaired locally; server-side revocation failed: %s", revoke_error)
        return _redirect_home(
            request,
            error=(
                "Device unpaired locally and the tunnel is stopped, but the server did not "
                f"confirm that the device token was revoked ({revoke_error}). Local pairing data "
                "is deleted; if the problem persists, remove the device in your LinumIQ account."
            ),
        )
    LOG.info("Device unpaired.")
    return _redirect_home(request, ok="Device unpaired. Tunnel stopped.")


def _revoke_device_token(device_token: str, tokens: Tuple[Any, ...] = ()) -> Optional[str]:
    """DELETE /api/device/tunnel. Returns None on success (also when the
    server no longer accepts the token: 401), else a short reason, with
    ``device_token`` and ``tokens`` (tokens whose files unpair has already
    removed) redacted."""
    try:
        code, body = _http_json("DELETE", _backend_url("/api/device/tunnel"), bearer=device_token)
    except BackendUnavailable as exc:
        return cfg.sanitize_text(exc)
    except FlashError as exc:
        return exc.message
    if 200 <= code < 300:
        return None
    if code == 401:
        LOG.info("Backend no longer accepts this device token (already revoked).")
        return None
    return f"HTTP {code}: {_error_text(body, tokens=(device_token, *tokens))}"


# ---------------------------------------------------------------------------
# ASGI application
# ---------------------------------------------------------------------------
# The route functions above are plain (sync) functions - easy to unit-test
# with a Request object. Starlette runs sync endpoints in its thread pool;
# the thin endpoints below adapt them (JSON bodies, form parsing).

#: Limits for the only form the panel parses (subdomain change: the
#: subdomain and the CSRF token).
_FORM_LIMITS = {"max_files": 0, "max_fields": 4, "max_part_size": 1024}


async def _health_endpoint(_request: Request) -> Response:
    return PlainTextResponse("ok")


def _status_endpoint(_request: Request) -> Response:
    return JSONResponse(api_status())


def _poll_endpoint(_request: Request) -> Response:
    return JSONResponse(pair_poll())


def _integration_status_endpoint(request: Request) -> Response:
    """GET/HEAD /integration/v1/status. The second lock: only a request the
    IngressGuard let through integration_api.check gets the document; any
    other is answered exactly like an unknown path."""
    if not integration_api.passed_check(request.scope):
        return PlainTextResponse("Not Found", status_code=status.HTTP_404_NOT_FOUND)
    return JSONResponse(integration_status(), headers=dict([integration_api.NO_STORE]))


async def _subdomain_endpoint(request: Request) -> Response:
    async with request.form(**_FORM_LIMITS) as form:
        value = form.get("subdomain")
    return await run_in_threadpool(subdomain_change, request, value if isinstance(value, str) else "")


_ROUTES = [
    Route("/_health", _health_endpoint, methods=["GET"]),
    Route("/", index, methods=["GET"]),
    Route("/api/status", _status_endpoint, methods=["GET"]),
    Route("/pair/start", pair_start, methods=["POST"]),
    Route("/pair/poll", _poll_endpoint, methods=["POST"]),
    Route("/tunnel/refresh", tunnel_refresh, methods=["POST"]),
    Route("/subdomain/change", _subdomain_endpoint, methods=["POST"]),
    Route("/unpair", unpair, methods=["POST"]),
    Route(integration_api.STATUS_PATH, _integration_status_endpoint, methods=["GET"]),
]
if (HERE / "static").is_dir():
    _ROUTES.append(Mount("/static", StaticFiles(directory=str(HERE / "static")), name="static"))

_starlette = Starlette(
    routes=_ROUTES,
    lifespan=_lifespan,
    exception_handlers={FlashError: _flash_error_handler, BackendUnavailable: _backend_error_handler},
)

#: What uvicorn serves (``uvicorn app:app``): every request passes the
#: IngressGuard first, including static files and 404s.
app = IngressGuard(_starlette)
