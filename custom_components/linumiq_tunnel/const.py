"""Constants of the LinumIQ Tunnel integration."""

from .companion.product import Product

DOMAIN = "linumiq_tunnel"

PRODUCT = Product(
    domain=DOMAIN,
    name="LinumIQ Tunnel",
    # panel_title in linumiq-tunnel/config.yaml
    panel_title="LinumIQ Tunnel",
    repository_url="https://github.com/LinumIQ/ha-linumiq-tunnel",
    app_slug="linumiq_tunnel",
    app_folder="linumiq-tunnel",
    # Version 3 marks the new repository; older versions have no integration API
    first_api_version="3.0.0",
    old_app_id="2644ca2c_frp_tunnel",
    old_app_name="FRP Tunnel",
    # The tunnel's address names the installation
    redact_keys=frozenset({"subdomain", "public_url"}),
)

# The values of "state" in the app's status payload, in the app's order
TUNNEL_STATES = (
    "blocked",
    "unpaired",
    "pairing",
    "no_tunnel",
    "stopped",
    "login_failed",
    "unreachable",
    "connecting",
    "connected",
)
