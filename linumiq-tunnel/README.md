# LinumIQ Tunnel for Home Assistant

[![Home Assistant app](https://img.shields.io/badge/Home%20Assistant-App-blue.svg)](https://www.home-assistant.io/docs/apps-and-integrations/)
[![License](https://img.shields.io/badge/License-Apache%202.0-green.svg)](../LICENSE)

A Home Assistant app that runs the upstream
[`fatedier/frp`](https://github.com/fatedier/frp) **client** (`frpc`) to
expose your local Home Assistant instance over a persistent reverse tunnel
to a remote frps server — by default the LinumIQ tunneling service at
`linumiq.net`.

Up to version 2.4.3 this app was called **FRP Tunnel** and came from the
repository `LinumIQ/ha-apps`. See
[Moving from the old repository](DOCS.md#moving-from-the-old-repository).

## Features

- **Zero-config pairing**: Open the ingress panel, click a button, approve
  in your browser — done. No manual tokens or subdomain config.
- **Outbound-only, TLS-encrypted connection** to frps (no inbound
  port-forwarding required); the frps certificate is **verified** against the
  certificate authority provided by your LinumIQ account's server - and frpc
  is never started unverified once the server requires verification. HTTPS
  for your public address ends at LinumIQ's server, so the connection
  between your browser and Home Assistant is not end-to-end encrypted (see
  [Where HTTPS ends](DOCS.md#where-https-ends)).
- **Least privilege**: frpc runs as an unprivileged user with an empty
  environment under a strict AppArmor profile and cannot read the app's
  Supervisor API token; the panel answers only Home
  Assistant's ingress proxy; pairing secrets are never put into Home
  Assistant backups.
- **Stable public URL**: `https://<subdomain>.linumiq.net`.
- **Server-managed settings**: the frps endpoint, public domain and frps
  certificate authority come from your LinumIQ account and are re-applied on
  every restart, on refresh and automatically (every 12-24 h and after
  repeated login failures).
- **Ingress management panel**: view connection status and the paired
  account, change subdomain, refresh the tunnel configuration, unpair — all
  from within Home Assistant.
- **Companion integration (optional)**: the **LinumIQ Tunnel** integration
  from the Home Assistant Marketplace installs and starts the app and shows
  the tunnel's status, connection, problems and public URL as entities. It
  reads a small status document that only Home Assistant Core can fetch, with
  a token, and that carries no secret. Its switches and its **Configure**
  dialog hold the app's start settings and options (see
  [The integration's switches and Configure](DOCS.md#the-integrations-switches-and-configure)).
- **Pinned upstream `frpc` v0.72.0** (checksum-verified).
- **s6-overlay v3** with auto-restart on crash.
- **Tested**: unit tests, an AppArmor smoke test and an end-to-end harness
  that pairs a real container against a LinumIQ stack (`tests/`).

## Quick Start

1. Sign up at [app.linumiq.net](https://app.linumiq.net) (or create an
   account during the pairing flow).
2. Install the app: through the **LinumIQ Tunnel** integration from the Home
   Assistant Marketplace, or directly by adding the repository
   `https://github.com/LinumIQ/ha-linumiq-tunnel` to the app store
   (**Settings > Apps > App store > Repositories**) and installing
   **LinumIQ Tunnel**. Both ways are described under
   [Installation](DOCS.md#installation).
3. Start the app if it does not run, then open its panel: **Open Web UI**
   on the app's page (**Settings > Apps > LinumIQ Tunnel**), or the sidebar
   entry **LinumIQ Tunnel**, which the integration's setup switches on when
   it installs the app.
4. Click **Start Pairing**, then open the link shown on screen.
5. Sign in and approve the device.
6. Your Home Assistant is now reachable at your public URL!

See [DOCS.md](DOCS.md) for the full configuration reference and
troubleshooting guide.
