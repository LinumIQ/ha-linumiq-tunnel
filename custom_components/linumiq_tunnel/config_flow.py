"""The config flow of the LinumIQ Tunnel integration."""

from .companion.flow import CompanionConfigFlow
from .const import DOMAIN, PRODUCT


class LinumiqTunnelConfigFlow(CompanionConfigFlow, domain=DOMAIN):
    """Install and start the LinumIQ Tunnel app, then add its entry."""

    product = PRODUCT
