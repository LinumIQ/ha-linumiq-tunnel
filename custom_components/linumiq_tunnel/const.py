"""Constants of the LinumIQ Tunnel integration."""

from .companion.product import OptionSection, OptionsLayout, Product

DOMAIN = "linumiq_tunnel"

# Configure: the options of linumiq-tunnel/config.yaml (the tests compare
# them with config.yaml). log_level is the only one a user sets; the others
# are the development overrides of DOCS.md, which stay on the app's own
# Configuration tab and are kept as they are.
OPTIONS_LAYOUT = OptionsLayout(
    sections=(OptionSection(key="logging", options=("log_level",)),),
    hidden=frozenset(
        {
            "verify_server",
            "app_base",
            "api_base",
            "server_addr",
            "server_port",
            "domain_base",
            "local_host",
            "local_port",
        }
    ),
    # The form is short: the start-up settings open as well
    startup_open=True,
)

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
    options_layout=OPTIONS_LAYOUT,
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
