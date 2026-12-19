# LinumIQ Tunnel

Reach your Home Assistant from anywhere at `https://<subdomain>.linumiq.net`, without
opening a port on your router.

The **LinumIQ Tunnel** app keeps an outbound, encrypted connection from your Home Assistant
to the LinumIQ tunnel service. You pair it with your LinumIQ account in your browser: open the
app's panel, click **Start Pairing**, sign in and approve. There are no tokens or files to
copy. You need a LinumIQ account ([app.linumiq.net](https://app.linumiq.net); you can also
create one while pairing).

**What LinumIQ's server can see.** HTTPS for `https://<subdomain>.linumiq.net` ends at
LinumIQ's server, not at your Home Assistant. The server holds the certificate for this
address, decrypts each request and sends it on to your Home Assistant through the tunnel,
which has its own encryption. So the connection between your browser and Home Assistant is
not end-to-end encrypted: everything you exchange with Home Assistant through this address
is readable on LinumIQ's server, including the user name and password you log in with. If
HTTPS has to end on your own machine, let your machine serve HTTPS itself instead, for
example with [Caddy mTLS Proxy](https://github.com/LinumIQ/ha-caddy-mtls), which needs a
domain of your own and a port forwarding on your router.

This repository holds two parts:

- **the app**, which does the work: it runs the tunnel and has a panel inside Home Assistant
  for pairing, your subdomain and the connection state;
- **the integration** (optional), which installs and starts the app for you and shows the
  tunnel's state as entities that you can use on dashboards and in automations.

The app works without the integration.

Requirements: Home Assistant OS or a Supervised installation (apps run under the
Supervisor), on a 64-bit ARM (aarch64) or x86-64 (amd64) machine.

## Install with the Marketplace (recommended)

Needs Home Assistant 2026.11 or newer.

<!-- ha-marketplace:exclude-start -->
[![Open this repository in the Marketplace of your Home Assistant.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=LinumIQ&repository=ha-linumiq-tunnel&category=integration)
<!-- ha-marketplace:exclude-end -->

1. Install the integration **LinumIQ Tunnel** from the Marketplace. Home Assistant then opens
   its setup. If it does not, restart Home Assistant if it asks you to, then go to
   **Settings > Devices & services > Add integration** and choose **LinumIQ Tunnel**.
2. Confirm. The integration adds the app repository
   `https://github.com/LinumIQ/ha-linumiq-tunnel` to your Home Assistant, installs the app
   (the download takes a few minutes) and starts it. Keep the dialog open until the setup
   has finished: Home Assistant takes a setup to its next step only while its dialog is
   open. If the dialog was closed or the browser lost its connection, start the setup
   again (close the old dialog first if it is still open somewhere): **Set up** on the
   integration's page in the Marketplace, or **Settings > Devices & services > Add
   integration**. It continues from the state the app is in (see
   [Troubleshooting](linumiq-tunnel/DOCS.md#troubleshooting)).
3. Finish the last dialog (**Skip and finish**, or **Finish** once you have changed the
   name or the area). Home Assistant opens the service's page, where **Visit** opens the
   app's panel.

Then pair the app (see [Getting started](#getting-started)).

Until this repository is listed in the Marketplace's catalog, the Marketplace asks you to
add it as a custom repository first, which needs a GitHub account connected to the
Marketplace.

## Install only the app

If you do not want the integration, install the app directly. This button (Home Assistant
2026.2 or newer) asks you to add the repository and then opens the app's page, where you
click **Install** and then **Start**:

[![Open the LinumIQ Tunnel app in your Home Assistant.](https://my.home-assistant.io/badges/supervisor_app.svg)](https://my.home-assistant.io/redirect/supervisor_app/?app=f3650166_linumiq_tunnel&repository_url=https%3A%2F%2Fgithub.com%2FLinumIQ%2Fha-linumiq-tunnel)

Or by hand:

1. Go to **Settings > Apps > App store**, open the menu (⋮) and choose **Repositories**.
2. Add exactly this address (no trailing `/`, no `.git`):

   ```
   https://github.com/LinumIQ/ha-linumiq-tunnel
   ```

3. Install **LinumIQ Tunnel** from the store and start it.

Without the integration, Home Assistant logs the error `Cannot find integration
linumiq_tunnel` each time it starts and each time the app starts: the app announces itself
for the integration, and nothing takes the announcement. It does no harm (see
[Troubleshooting](linumiq-tunnel/DOCS.md#troubleshooting)).

## Getting started

1. Open the app's panel: **Open Web UI** on the app's page (**Settings > Apps > LinumIQ
   Tunnel**), shown while the app runs. With the integration, **Visit** on its service page
   opens it too (**Settings > Devices & services > LinumIQ Tunnel**, then the service
   **LinumIQ Tunnel**). For an entry in the sidebar, switch on **Show in sidebar** on the
   app's page; Home Assistant leaves it off when an app is installed.
2. Click **Start Pairing**. A pairing code and a link appear.
3. Open the link in any browser, sign in to your LinumIQ account and approve the device.
4. Back in the panel, the tunnel is live: Home Assistant is reachable at your public address
   `https://<subdomain>.linumiq.net`.

In the same panel you can change the subdomain, refresh the tunnel's settings or unpair the
device at any time.

## What the integration shows

One service, **LinumIQ Tunnel**, with these entities:

| Entity | What it tells you |
|---|---|
| Running | whether the app is running |
| Connected | whether the tunnel is connected |
| Status | the tunnel's state: blocked, unpaired, pairing, no tunnel, stopped, login failed, unreachable, connecting or connected |
| Public URL | your public address, unknown while the app is not paired |
| Problem | on when something needs your attention; its `messages` attribute says what, in a few fixed sentences; the details are in the app's panel |

The integration checks the app every 30 seconds. A stopped app is a normal state: *Running*
is off and the other entities are unavailable until the app runs again. Removing the
integration leaves the app installed and running. The integration's diagnostics download
(on its page under **Settings > Devices & services**) never contains the app's token.

Home Assistant's own Supervisor integration has an entity named *Running* for every app too
(disabled unless you enable it), so the entity ID of one of the two gets a suffix such as
`_2`.

## Moving from the old repository

Up to version 2.4.3 this app was called **FRP Tunnel** and came from the repository
`https://github.com/LinumIQ/ha-apps`. Since 3.0.0 it is **LinumIQ Tunnel** from this
repository, and new versions are published here only. For Home Assistant these are two
different apps: the old one is not updated into the new one.

Your LinumIQ account, your tunnel and its subdomain stay; you pair the new app again. In
short: unpair the old **FRP Tunnel** in its panel, uninstall it, install **LinumIQ Tunnel**
and pair it. The steps, and what to set again, are in the app's documentation:
[Moving from the old repository](https://github.com/LinumIQ/ha-linumiq-tunnel/blob/main/linumiq-tunnel/DOCS.md#moving-from-the-old-repository).

## Documentation and help

- [The app's documentation](https://github.com/LinumIQ/ha-linumiq-tunnel/blob/main/linumiq-tunnel/DOCS.md):
  how the tunnel works, options, security notes, troubleshooting. Home Assistant also shows
  it on the app's **Documentation** tab.
- [Changelog](https://github.com/LinumIQ/ha-linumiq-tunnel/blob/main/linumiq-tunnel/CHANGELOG.md)
  and [GitHub releases](https://github.com/LinumIQ/ha-linumiq-tunnel/releases): what changed
  in each version. The app and the integration carry the same version number. Each version is
  therefore offered twice: as an update of the app, and in the Marketplace as an update of the
  integration, after which Home Assistant asks for a restart. That is also so when only one of
  the two changed; the release notes say which.
- [Issues](https://github.com/LinumIQ/ha-linumiq-tunnel/issues): report a problem or suggest
  an improvement. Please do not post tokens, pairing codes or your public address.

## Licence

Apache License 2.0, see [LICENSE](https://github.com/LinumIQ/ha-linumiq-tunnel/blob/main/LICENSE);
third-party parts are listed in [NOTICE](https://github.com/LinumIQ/ha-linumiq-tunnel/blob/main/NOTICE).
The LinumIQ name and logo and the product icons and logos are trademarks of LinumIQ and are
not covered by the licence.
