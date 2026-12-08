"""Values the tests of the LinumIQ Tunnel integration share."""

from typing import Any

from custom_components.linumiq_tunnel.const import DOMAIN, PRODUCT

COMPONENT = f"custom_components.{DOMAIN}"

HOST = "f3650166-linumiq-tunnel"
PORT = 8099
TOKEN = "app-token-0123456789_abcdefghijklmnop"
NEW_TOKEN = "new-app-token-9876543210_zyxwvutsrq"
ANNOUNCEMENT: dict[str, Any] = {"host": HOST, "port": PORT, "token": TOKEN, "api": 1}
ENTRY_DATA: dict[str, Any] = {
    "slug": PRODUCT.app_id,
    "host": HOST,
    "port": PORT,
    "token": TOKEN,
}
STATUS_URL = f"http://{HOST}:{PORT}/integration/v1/status"
# The section the app's documentation and the abort text link to
MOVING_URL = (
    "https://github.com/LinumIQ/ha-linumiq-tunnel/blob/main/linumiq-tunnel/DOCS.md"
    "#moving-from-the-old-repository"
)

# Options of a freshly installed app, and what the setup's form enters
INSTALL_OPTIONS: dict[str, Any] = {"log_level": "info"}
FORM_OPTIONS: dict[str, Any] = {}

STATUS: dict[str, Any] = {
    "api": 1,
    "app": "linumiq_tunnel",
    "state": "connected",
    "paired": True,
    "connected": True,
    "subdomain": "myhome",
    "public_url": "https://myhome.example.com",
    "tls_verified": True,
    "problem": False,
    "messages": [],
}
