# LinumIQ Tunnel - Documentation

This app exposes your local Home Assistant instance to the public
internet via a persistent reverse tunnel (`frpc`) connected to the
LinumIQ tunneling service at `linumiq.net`.

**No manual tokens or configuration files are needed.** The app
includes an ingress management panel that walks you through a secure
browser-based device-pairing flow (OAuth2 Device Authorization Grant).
Once paired, your Home Assistant is reachable at
`https://<subdomain>.linumiq.net`.

HTTPS for this address ends at LinumIQ's server, not at your Home
Assistant. The connection is therefore not end-to-end encrypted: everything
you exchange with Home Assistant through this address is readable on
LinumIQ's server (see [Where HTTPS ends](#where-https-ends)).

Up to version 2.4.3 this app was called **FRP Tunnel** and came from another
repository: see [Moving from the old repository](#moving-from-the-old-repository).

## Installation

The app needs Home Assistant OS or a Supervised installation (apps run under
the Supervisor). There are two ways to install it.

### With the companion integration (recommended)

The **LinumIQ Tunnel** integration is installed from the Home Assistant
Marketplace (Home Assistant 2026.11 or newer). It adds this app's repository,
installs and starts the app, and shows the tunnel's state in Home Assistant
(entities *Running*, *Connected*, *Status*, *Public URL* and *Problem*, see
[Status for the companion integration](#status-for-the-companion-integration)).
The app's settings and start behaviour are on the app's own page, with the
integration or without (see [The app's page: settings and start](#the-apps-page-settings-and-start)).

1. Open the integration in the Marketplace:
   [Open in the Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=LinumIQ&repository=ha-linumiq-tunnel&category=integration).
   Until the repository is listed in the Marketplace's catalog, the
   Marketplace asks to add it as a custom repository, which needs a GitHub
   account connected to the Marketplace.
2. Install the integration. Home Assistant then opens its setup. If it does
   not, restart Home Assistant if it asks you to (it asks only when an
   earlier copy of the integration was loaded since Home Assistant last
   started, for example after removing and installing it again), then go to
   **Settings > Devices & services > Add integration > LinumIQ Tunnel**.
3. Confirm: the integration adds the repository
   `https://github.com/LinumIQ/ha-linumiq-tunnel`, installs the app (the
   download takes a few minutes), switches on its **Show in sidebar** (the
   panel appears in the sidebar as **LinumIQ Tunnel**) and starts it. Keep
   the dialog open until the setup has finished (if it was closed before
   that, see [Troubleshooting](#troubleshooting)). The last dialog's text
   links to the panel and to the tabs **Configuration** and **Info** of the
   app's page. When you finish that dialog (**Skip and finish**, or
   **Finish** once you have changed the name or the area), Home Assistant
   opens the service's page, where **Visit** opens the app's panel. An app
   that was installed before keeps its **Show in sidebar** as it is.
4. Pair the app (see [Quick Start](#quick-start)).

The app works without the integration. Removing the integration leaves the
app installed and running.

### Directly as an app

[Open the app in your Home Assistant](https://my.home-assistant.io/redirect/supervisor_app/?app=f3650166_linumiq_tunnel&repository_url=https%3A%2F%2Fgithub.com%2FLinumIQ%2Fha-linumiq-tunnel)
(Home Assistant 2026.2 or newer): Home Assistant asks to add the repository,
then opens the app's page; click **Install** and then **Start**.

By hand: **Settings > Apps > App store > Repositories**, add
`https://github.com/LinumIQ/ha-linumiq-tunnel` exactly like this (no trailing
`/`, no `.git`: Home Assistant derives the app's ID, `f3650166_linumiq_tunnel`,
from the address), then install **LinumIQ Tunnel** from the store and start
it.

## Quick Start

1. Open the app's panel: **Open Web UI** on the app's page (**Settings >
   Apps > LinumIQ Tunnel**), shown while the app runs. With the
   integration, **Visit** on its service page opens it too (**Settings >
   Devices & services > LinumIQ Tunnel**, then the service **LinumIQ
   Tunnel**), and so does the link in the setup's closing text. The panel
   has an entry in the sidebar, **LinumIQ Tunnel**, while **Show in
   sidebar** is on: the integration's setup switches it on when it installs
   the app; when you install the app directly, Home Assistant leaves it
   off. Change it on the app's page, tab **Info**.
2. Click **Start Pairing**.
3. A pairing code (e.g. `XXXX-XXXX`) and a link appear. Open the link in
   any browser.
4. Sign in to your LinumIQ account (or create one via the signup page).
5. Approve the device when prompted.
6. Return to the app panel - your tunnel is live!

You can change the subdomain, refresh the tunnel configuration or unpair
the device from the same panel at any time.

## The app's page: settings and start

The app's settings and its start behaviour are on its own page,
**Settings > Apps > LinumIQ Tunnel**, whether the app was installed
through the integration or directly. The integration has no switches and
no settings of its own; the closing text of its setup links to the two
tabs below.

- **Info**: **Start**, **Stop** and **Restart**; **Open Web UI**, shown
  while the app runs; and the switches **Start on boot** (on: the
  Supervisor starts the app when the machine starts; off: the app runs
  only once you start it), **Watchdog** (the Supervisor restarts the app
  after a crash), **Auto update** (the Supervisor installs a new version of
  the app by itself) and **Show in sidebar** (the sidebar entry **LinumIQ
  Tunnel**).
- **Configuration**: the app's options (see
  [Configuration Options](#configuration-options)): `log_level`, and the
  overrides of [Advanced (development / E2E testing)](#advanced-development--e2e-testing).
  The app reads them when it starts: when you **Save** while it runs, Home
  Assistant asks whether to restart it, and the new values take effect
  once it has restarted.

The tunnel is the app: if you reach Home Assistant only through it,
**Stop**, a restart, or **Start on boot** off and a restart of the machine
take that way in away until the app runs again; a stopped app cannot be
started again through the tunnel it ran.

Version 3.1.0 of the integration had five switches and a **Configure**
dialog for these settings as well. Since 3.2.0 they are only on the app's
page, and the integration's update removes the switch entities from Home
Assistant. An automation that started or stopped the app with the switch
**App** can use the actions **Home Assistant Supervisor: Start app** and
**Stop app** (`hassio.app_start`, `hassio.app_stop`) or the start/stop
switch that Home Assistant's Supervisor integration has for every app
(disabled unless you enable it); that integration has no entity that sets
the other four settings, and its update entity for the app shows
**Auto update** as the attribute `auto_update`.

## Moving from the old repository

Up to version 2.4.3 the app was called **FRP Tunnel** and was installed from
the repository `https://github.com/LinumIQ/ha-apps` (app ID
`2644ca2c_frp_tunnel`). Since 3.0.0 it is **LinumIQ Tunnel** from
`https://github.com/LinumIQ/ha-linumiq-tunnel` (app ID
`f3650166_linumiq_tunnel`). New versions are published in the new repository
only.

For Home Assistant these are two different apps: the old one is not updated
into the new one, and nothing moves over by itself - not the pairing, not
the options, not the sidebar entry. Home Assistant has no way to move an
app's private data to another app ID, and the old app's backups restore the
old app.

**What stays:** your LinumIQ account, your tunnel with its subdomain and
public address `https://<subdomain>.linumiq.net` (they belong to your
account, not to the app installation) and the tunnel's settings on the
server.

**What you set again:** the pairing (the new app is a new device), options
you changed in the old app's **Configuration** tab (normally none), and the
app's own switches on its page (*Start on boot*, *Watchdog*, *Auto update*,
*Show in sidebar*).

**What Home Assistant itself does not carry over:** the entities the
Supervisor integration keeps for the old app (its update entity, whether it
is running, and so on) are removed by Home Assistant itself, up to 15
minutes after the old app is uninstalled, and the new app's entities get new
entity IDs (they follow the new app and its name). Automations, scripts and
dashboard cards that name the old app ID (`2644ca2c_frp_tunnel`, for
example in an action that starts or restarts the app), its entities or its
panel URL have to be changed to the new app by hand.

Steps:

1. Open the old **FRP Tunnel** panel and click **Unpair**. This stops the
   tunnel and revokes the old app's device token on the LinumIQ server. Do
   it before you uninstall: the old app's data, and with it the only copy of
   that token, is deleted with the app. And two paired copies would compete
   for the same subdomain: the tunnel server gives it to the copy that
   registers first and refuses the other, which tries again every 30
   seconds and takes over whenever the first one loses its connection - so
   your address could lead to either Home Assistant. If the panel reports
   that the server did not confirm the revocation, remove the old device on
   the *Security* page of your LinumIQ account instead.
2. Note any options you changed in the old app's **Configuration** tab.
3. Uninstall the old app (**Settings > Apps > FRP Tunnel > Uninstall**).
   You can then remove the repository `https://github.com/LinumIQ/ha-apps`
   from the app store unless another app from it is still installed (Home
   Assistant refuses to remove a repository whose apps are installed).
4. Install **LinumIQ Tunnel** (see [Installation](#installation)). Setting
   up the companion integration stops with a message while the old app is
   still installed, with a link to this section.
5. Open the new app's panel and pair it (see [Quick Start](#quick-start)).
   The approval page asks which subdomain the app should use: keep **Use my
   current subdomain** (it is selected already). The app then receives your
   existing tunnel, and its panel shows your subdomain and public address
   as before. **Use a different subdomain** would change your public
   address. Your public address is unreachable from step 1 until the new
   app is connected.
6. Set the options from step 2 again and restart the app.

*(Carried out on Home Assistant OS 18.4 with Home Assistant 2026.12.1, from
FRP Tunnel 2.4.3 to LinumIQ Tunnel 3.0.1, against LinumIQ's test
environment. The approval in step 5 was sent to the server directly, as the
page sends it for **Use my current subdomain**.)*

## How It Works

- The ingress panel calls `POST /api/device/code` on the LinumIQ web app
  to obtain a per-session device code and user-facing verification code.
- You approve the device in your browser at the verification URL.
- The panel polls `POST /api/device/token` with the device code until
  the backend returns a long-lived `device_token` (stored immediately).
- The panel then fetches the tunnel configuration (`GET /api/device/tunnel`
  with the device token): `subdomain`, the per-tunnel frp `token`, the
  server settings `server_addr`, `server_port` and `domain_base`, the
  `server_name` and certificate authority (`server_ca_pem`) of the tunnel
  server, and your account's masked e-mail address (`account_email_masked`).
- Everything is validated and persisted in `/data/frp-state.json`; the panel
  renders `/data/frpc.toml` (and `/data/frps-ca.pem`) and restarts `frpc`.
- `frpc` connects to the remote `frps` server over TLS, **verifies its
  certificate** against the pinned certificate authority, authenticates with
  the per-tunnel token, and registers the HTTP proxy for
  `<subdomain>.<domain_base>`.
- The panel shows which account the app is paired with ("Paired with
  g\*\*\*@example.com"): if that is not your account, unpair immediately.

### Where the tunnel settings come from

The LinumIQ server tells the app which frps endpoint and public domain to
use, so the server can move them without an app update. For each of
`server_addr`, `server_port` and `domain_base` the app uses, in order:

1. the **app option** (advanced override), but only if you explicitly set
   it to a non-empty, valid value;
2. the **server-provided value** stored at pairing / refresh time;
3. the **built-in default** (`linumiq.net`, `7000`; `domain_base` falls back
   to `server_addr` and then to `linumiq.net`).

Older servers that do not send `domain_base` keep working through the
fallback. Invalid server values are ignored (and logged) rather than written
to `frpc.toml`. The app log shows the effective values and their origin on
every start, e.g.
`server=linumiq.net:7000 (addr from server, port from server), domain_base=linumiq.net (from server)`.

**Why an explicitly set option beats the server value.** The options are
empty by default, so on a normal installation the server-provided values
always apply. Someone who *does* set `server_addr`, `server_port` or
`domain_base` has deliberately pointed the app somewhere else - a
development stack, a staging frps, or the end-to-end test harness pinning the
endpoint it is about to verify - and the server they pair with must not be
able to silently undo that. Clearing the option hands control back to the
server. (The platform design document, DESIGN.md section 4, words this as
"options remain as fallbacks for very old servers", i.e. server value over
option; the app intentionally implements *explicit option > server value >
default* instead, which is identical for every installation that leaves the
options unset.)

### Which port of Home Assistant the tunnel forwards to

The tunnel forwards to Home Assistant itself (`local_host` `homeassistant`).
Since Home Assistant 2026.8 a **new** Home Assistant OS installation serves
Home Assistant on port **80**; existing installations keep their port (8123
or whatever is set under **Settings > System > Network**). The app
therefore asks the Supervisor for Home Assistant's port
(`GET http://supervisor/core/info`, which needs the read-only Supervisor API
access the app declares with `hassio_api`) and uses, in order:

1. the `local_port` **option**, if you set it;
2. **Home Assistant's port as the Supervisor reports it** - only while
   `local_host` is `homeassistant` (another `local_host` is a different
   service, whose port the Supervisor does not know);
3. the default **8123** - when the Supervisor API is not available (a
   warning is logged; outside Supervisor, e.g. in the E2E harness, no request
   is made at all).

The renderer asks on every frpc (re)start, the panel at most every 5 minutes
(every minute while the API is unavailable). The log shows the result, e.g.
`local=homeassistant:80 (port from supervisor)`; the panel's *Forwarding* row
adds "Home Assistant's port, reported by the Supervisor". After changing Home
Assistant's port, restart the app (or click **Refresh tunnel config**
after a few minutes).

### Re-rendering and refresh

`/data/frpc.toml` is regenerated from the state file and the options every
time `frpc` (re)starts, so a changed server value or option takes effect on
the next restart. **Refresh tunnel config** in the panel re-fetches the
tunnel settings from your account (and restarts `frpc` only when something
changed). Use it after renaming your subdomain in the LinumIQ dashboard: the
rename rotates the tunnel token.

The panel also refreshes **automatically**, exactly like the button:

- once whenever the app starts;
- every 12-24 hours (a random time in that window, so installations do not
  all call the server at once; after a failed attempt - server unreachable -
  again after one hour). This also keeps your device marked as in use: the
  LinumIQ server expires devices that have not been seen for 180 days;
- after 3 consecutive failed logins of `frpc` with the current configuration
  that reached the tunnel server (certificate verification or authentication
  failed - typically because the server rotated its certificate authority or
  the tunnel token). Network errors (server unreachable) do not count. This
  trigger fires at most every 10 minutes and backs off to every 6 hours while
  the failures continue.

The panel's status card shows the time and result of the last automatic
refresh ("Config refresh").

### Transport encryption and server verification (TLS)

The generated configuration sets `transport.tls.enable = true`, so the control
connection to frps and all proxied traffic between the app and the LinumIQ
server are TLS-encrypted.

Since 2.2.0 frpc also **verifies the tunnel server** (`verify_server`, on by
default). The LinumIQ server sends the certificate authority (CA) that signed
the frps certificate and the name the certificate is issued for
(`server_ca_pem`, `server_name`) over the authenticated HTTPS device API. The
app accepts only X.509 CA certificates (no private keys, no leaf
certificates, nothing else in the PEM), stores the CA in the state file,
writes it to `/data/frps-ca.pem` and pins it in `frpc.toml`
(`transport.tls.trustedCaFile`, `transport.tls.serverName`). frpc then only
talks to an frps whose certificate chains to that CA and is valid for that
name - an attacker on the network path can no longer impersonate the server,
read the tunnel token or the proxied Home Assistant traffic.

- **Only real CA certificates are pinned.** Each certificate must be exactly
  one DER-encoded X.509 v3 certificate (no trailing data) with the
  basicConstraints extension `CA:TRUE`; leaf certificates, X.509 v1 roots and
  certificates without basicConstraints are rejected, like private keys or
  anything else in the PEM. Certificates that are expired or not yet valid
  are flagged in the panel.
- **The CA is never silently dropped.** If a later response does not contain
  a CA (for example after a server rollback), contains an invalid one, or one
  that is expired / not yet valid while the pinned one is still valid, the
  app keeps the last known CA and the panel shows a yellow warning. A new
  valid CA from the server (rotation) replaces the old one and restarts frpc.
- **Verification fails closed.** The pinned CA is validated again every time
  `frpc.toml` is rendered. If it no longer passes (a damaged or tampered state
  file), frpc keeps verifying against the last valid CA it was given
  (`/data/frps-ca.pem`, yellow banner). If there is no valid CA at all - also
  when the server sent a CA but never a valid one - **frpc is not started**:
  the log says `frpc is NOT started: no valid certificate authority for the
  tunnel server` and the panel shows a red banner. The app never falls back
  to an unverified connection once the server has asked for verification;
  **Refresh tunnel config** fetches the current CA.
- **Older servers** (before contract v2.2) send no CA. The connection is then
  encrypted but not verified, and the panel says so in a yellow banner; the
  next **Refresh tunnel config** after the server update pins the CA.
- **`verify_server: false`** (advanced option) turns verification off
  explicitly - only for troubleshooting or a development frps without that
  CA. The panel shows a permanent warning while it is off.
- An explicit `server_addr` override does not change the certificate name:
  frpc still expects the server-provided `server_name`.

The panel's "Tunnel server" row shows the state:

- *TLS, certificate verified for `<server_name>`; CA `<subject>` until
  `<date>`; frpc logged in `<time>`* - only after frpc has actually logged in
  to the tunnel server with exactly the pinned CA and the current
  configuration (frpc's log output is watched for `login to server success`);
- *TLS, CA pinned for `<server_name>` - waiting for frpc to log in with it*;
- *TLS, login with the CA pinned for `<server_name>` failed* (plus a red
  banner with frpc's error, e.g. `x509: certificate signed by unknown
  authority`);
- *frpc not started: no valid CA for the tunnel server* (fail closed, see
  above);
- *TLS, certificate not verified* (no CA from the server, or
  `verify_server: false`).

### Where HTTPS ends

Your browser's connection to `https://<subdomain>.linumiq.net` always uses a
publicly trusted certificate, but that certificate is on LinumIQ's server:
HTTPS ends there, not at your Home Assistant. A request takes three steps:

1. **Your browser to LinumIQ's server**, across the internet: HTTPS. The
   server decrypts the request.
2. **LinumIQ's server to the app**, across the internet: the tunnel
   connection that frpc keeps to frps, encrypted with TLS; frpc verifies the
   tunnel server's certificate (see
   [Transport encryption and server verification](#transport-encryption-and-server-verification-tls)).
3. **The app to Home Assistant**, on your own machine: plain HTTP.

Home Assistant's answer takes the same steps back. The two steps across the
internet are encrypted, but separately, and they meet on LinumIQ's server:
there each request and each answer is unencrypted. This is not end-to-end
encryption between your browser and Home Assistant. Everything you exchange
with Home Assistant through your public address is readable on LinumIQ's
server, including the user name and password you log in with.

If HTTPS has to end on your own machine, let your machine serve HTTPS
itself instead, for example with
[Caddy mTLS Proxy](https://github.com/LinumIQ/ha-caddy-mtls), which needs a
domain of your own and a port forwarding on your router.

## Generated `frpc.toml`

Example (production):

```toml
# Generated by the LinumIQ Tunnel app from /data/frp-state.json and the
# app options. Re-rendered on every frpc (re)start: do not edit.
serverAddr = "linumiq.net"
serverPort = 7000
loginFailExit = false

# Encrypt the frpc <-> frps connection (control + proxied traffic).
transport.tls.enable = true
# Verify the frps certificate: it must chain to the CA provided by the
# LinumIQ server (pinned in the state file) and be valid for serverName.
transport.tls.trustedCaFile = "/data/frps-ca.pem"
transport.tls.serverName = "<server_name from the LinumIQ server>"

# Per-tunnel credential, validated by the frps auth plugin (metas.token).
[metadatas]
token = "<per-tunnel token>"

[log]
to = "console"
level = "info"

[[proxies]]
name = "<your subdomain>"
type = "http"
customDomains = ["<your subdomain>.linumiq.net"]
localIP = "homeassistant"
localPort = 8123  # Home Assistant's port from the Supervisor (80 on new installations)
```

frpc runs as the unprivileged system user `frpc`: `frpc.toml` and
`frps-ca.pem` are `root:frpc` mode 640 (frpc can read, not change them); the
state file with the device token is `root` mode 600 and unreadable for frpc.
Tokens are never written to the log and never returned by the panel.

frpc processes this file as a Go template (`{{ ... }}` actions, with access to
frpc's environment variables) before it parses it. The app therefore never
writes `{{`, `}}` or a backtick into it: every value is restricted to host
name / token characters, and the renderer checks every field and the whole
file once more before writing it. frpc is also started with an empty
environment (`PATH`, `HOME` and `TZ` only), so the app's Supervisor API
token is not in its environment - and the user `frpc` cannot read the token
from a file either (see [Security notes](#security-notes)).

## Configuration Options

The options are on the app's **Configuration** tab (**Settings > Apps >
LinumIQ Tunnel**), with the integration or without; after a change,
restart the app (see [The app's page: settings and start](#the-apps-page-settings-and-start)).

### User-facing

| Option      | Type | Default | Description |
| ----------- | ---- | ------- | ----------- |
| `log_level` | enum | `info`  | Log verbosity of the app and of frpc: `trace`, `debug`, `info`, `notice`, `warning`, `error`, `fatal`. With `debug` or `trace` the panel also logs one line per request. |

### Advanced (development / E2E testing)

These are optional overrides that let you point the app at a
development or staging backend. In production you should leave them
unset - the defaults point at the live LinumIQ service, and the server
provides `server_addr`, `server_port` and `domain_base`.

| Option        | Type   | Default                   | Description |
| ------------- | ------ | ------------------------- | ----------- |
| `verify_server` | bool | `true` (when unset)       | Verify the frps certificate against the CA provided by the LinumIQ server. Only an explicit `false` disables it (see [Transport encryption and server verification](#transport-encryption-and-server-verification-tls)). |
| `app_base`    | URL    | `https://app.linumiq.net` | Web app for browser pairing and the device API. |
| `api_base`    | URL    | `https://api.linumiq.net` | Backend (Supabase) API base URL. |
| `server_addr` | host   | server value, else `linumiq.net` | frps control host name or IP. |
| `server_port` | port   | server value, else `7000` | frps control port. |
| `domain_base` | domain | server value, else `server_addr` | Public domain suffix for the tunnel host (`<subdomain>.<domain_base>`). |
| `local_host`  | host   | `homeassistant`           | Local service host name or IP. |
| `local_port`  | port   | Home Assistant's port from the Supervisor (80 on new installations since 2026.8), else `8123` | Local service port. Set it only if the tunnel must forward elsewhere; see [Which port of Home Assistant the tunnel forwards to](#which-port-of-home-assistant-the-tunnel-forwards-to). |

An override is only applied when it is set to a non-empty value; clear the
field to go back to the server-provided value.

### Validation of options

Supervisor checks the option schema before the app starts (an invalid
value - e.g. `log_level: warn` - is refused with a message in the app's
Configuration tab / the Supervisor log, and the app does not start). The
app then validates every value again, more strictly (host names per
RFC 1123, IP literals without IPv6 zone IDs, `domain_base` with at least two
labels, http(s) URLs without user info, query or fragment). A value that
fails this second check never crashes the app: it is ignored (the next
precedence layer applies), logged as `Invalid app option: ...`, and the
panel shows a red **Invalid app configuration** banner naming the option
and what a valid value looks like. An invalid `app_base` (or an unreadable
`/data/options.json`) additionally blocks every call to the LinumIQ backend
(pairing, refresh, subdomain change and the server-side part of unpair),
because falling back to the production URL would silently pair a test
installation with production. Fix the option and restart the app.

### Upgrading from 2.0.x

Only installations that set the affected options need to change anything
(re-pairing is never needed - the tunnel token is migrated automatically):

| Option | Must be changed if it is ... | Refused by |
| ------ | ---------------------------- | ---------- |
| `log_level` | `warn` - select `warning` (2.0.x offered `warn`, which already broke the start). | Supervisor |
| `server_addr`, `local_host` | containing anything but letters, digits, `.`, `-` and `:` - e.g. an underscore (Docker names such as `my_service`), a space, `/`, `%` or a scheme (`https://...`). Use a DNS name without `_` or the IP address. | Supervisor |
| `server_addr`, `local_host` | not a valid host name / IP although it passes the schema - e.g. with a port (`host:8123`; use `server_port` / `local_port`), a trailing dot, an empty label (`a..b`) or a label starting/ending with `-`. | app (banner, value ignored) |
| `domain_base` | not at least two dot-separated labels of letters, digits and `-` - e.g. a single label, a leading `*.` or `.`, a trailing `.`, an underscore. | Supervisor |
| `domain_base` | an IP address, ending in an all-numeric label, or with a label that starts/ends with `-` or is longer than 63 characters. | app (banner, value ignored) |
| `app_base`, `api_base` | containing user info (`https://user:pw@...`), a query, a fragment or characters outside RFC 3986. | app (banner; an invalid `app_base` blocks backend calls) |

`server_port`, `local_port` and unset options are unaffected.

### Using the development stack

The LinumIQ development environment runs next to production with its own
dashboard, API, frps port and tunnel domain. A dev-stack server already
advertises its frps port and tunnel domain during pairing, so pointing the
app at the dev dashboard is enough:

```yaml
app_base: "https://app-dev.linumiq.net"
api_base: "https://api-dev.linumiq.net"
```

To pin the values explicitly (for example against a dev server that does not
yet send them), also set:

```yaml
server_addr: "linumiq.net"
server_port: 7001
domain_base: "dev.linumiq.net"
```

Pairing then happens at `https://app-dev.linumiq.net/activate` and the tunnel
is published at `https://<subdomain>.dev.linumiq.net`. After switching between
environments, unpair and pair again: device tokens are per environment.

## Backups and restore

Home Assistant backups of this app do **not** contain the pairing data
(`backup_exclude` in `config.yaml`): the device token and tunnel token
(`frp-state.json`), `frpc.toml`, the pinned CA (`frps-ca.pem`) and a pairing
in progress are left out, so a backup file never carries credentials for your
tunnel. The app options are still backed up, and so is the token of the
status endpoint for the companion integration (`integration_token`, see
[Status for the companion integration](#status-for-the-companion-integration)):
it opens nothing but that read-only status, and a restored app keeps
answering the Home Assistant it belongs to.

After restoring a backup (or restoring onto a new machine) the app starts
**unpaired**: open the panel and pair again. The device token of the old
installation is not revoked by the restore - remove the old device in your
LinumIQ account (or click **Unpair** on the old installation before you
retire it).

## Status for the companion integration

Since 3.0.0 the app serves a small, read-only status document for the
companion integration **LinumIQ Tunnel** (see [Installation](#installation)),
which turns it into entities. It is `GET /integration/v1/status` on the
panel's port 8099, a JSON object:

| Key | Meaning |
| --- | ------- |
| `api` | Version of this interface: `1`. New keys may be added without changing it. |
| `app` | `linumiq_tunnel` |
| `state` | One of the states below. |
| `paired` | Whether the app is paired with a LinumIQ account. |
| `connected` | `true` only in the state `connected`. |
| `subdomain`, `public_url` | Your subdomain and `https://<subdomain>.<domain>`, both checked again before they are sent (one DNS label; a valid host name - else `null`); `null` while not paired. |
| `tls_verified` | frpc has logged in with the pinned certificate authority (as the panel's "Tunnel server" row says "certificate verified"). |
| `problem` | `true` in the states `blocked`, `login_failed` and `unreachable`, and whenever the panel shows a red banner (tunnel server verification failed, invalid app configuration, frpc running although not paired). |
| `messages` | Up to 5 fixed sentences that name the problem: the reason for the state first, then other problems, and last a pointer to the app's panel for the details; empty without a problem. Only the sentences listed below. |

`state` is exactly one of (the first that applies):

| State | Meaning | Example |
| ----- | ------- | ------- |
| `blocked` | Not paired, and an option error stops every call to the LinumIQ server (an invalid `app_base`, an unreadable options file): no pairing is possible. | `{"state": "blocked", "paired": false, "problem": true, "messages": ["The app cannot pair: its configuration is invalid. Fix it in the app's Configuration tab and restart the app.", "The option app_base is invalid (expected an http(s) URL without user info, query or fragment).", "Open the LinumIQ Tunnel app's panel in Home Assistant for the details."]}` |
| `unpaired` | Not paired, no pairing in progress. | `{"state": "unpaired", "paired": false, "subdomain": null, "problem": false, "messages": []}` |
| `pairing` | A pairing code is shown and waits for approval. | `{"state": "pairing", "paired": false, "problem": false}` |
| `no_tunnel` | Approved, but the account has no tunnel yet: choose a subdomain in the panel. | `{"state": "no_tunnel", "paired": false, "problem": false}` |
| `stopped` | Paired, but frpc is not running (also while it is not started because no valid certificate authority is known - then with `problem` and the sentence *frpc is not started: ...*). | `{"state": "stopped", "paired": true, "connected": false, "subdomain": "myhome"}` |
| `login_failed` | Paired; frpc reaches the tunnel server, but its logins fail. | `{"state": "login_failed", "problem": true, "messages": ["frpc could not log in to the tunnel server with the pinned certificate authority.", "Open the LinumIQ Tunnel app's panel in Home Assistant for the details."]}` |
| `unreachable` | Paired; frpc cannot reach the tunnel server (network errors only). | `{"state": "unreachable", "problem": true, "messages": ["frpc cannot reach the tunnel server; it keeps retrying.", "Open the LinumIQ Tunnel app's panel in Home Assistant for the details."]}` |
| `connecting` | Paired and frpc running, but not logged in yet with the current configuration. | `{"state": "connecting", "connected": false, "problem": false}` |
| `connected` | Paired, frpc running and logged in. | `{"api": 1, "app": "linumiq_tunnel", "state": "connected", "paired": true, "connected": true, "subdomain": "myhome", "public_url": "https://myhome.linumiq.net", "tls_verified": true, "problem": false, "messages": []}` |

An option error of a paired app (for example an invalid `local_port`) does
not change the state - the app keeps the tunnel running from its stored
pairing - but sets `problem` and adds the sentences *Invalid app
configuration: ...* and *The option local_port is invalid (expected a port
1-65535).* to `messages`.

`messages` holds only these sentences, at most four of them and then the
last one:

- *The app cannot pair: its configuration is invalid. Fix it in the app's
  Configuration tab and restart the app.* (state `blocked`)
- *Invalid app configuration: fix it in the app's Configuration tab and
  restart the app.* (an option error in any other state)
- *The option `<name>` is invalid (expected `<what the option takes>`).* -
  one per invalid option; `<name>` is one of the app's own options
  (`app_base`, `api_base`, `server_addr`, `server_port`, `domain_base`,
  `local_host`, `local_port`, `log_level`, `verify_server`), never its value
- *The app's options cannot be read; the app uses its built-in defaults.*
- *frpc is not started: no valid certificate authority of the tunnel server
  is known, and the LinumIQ server requires a verified connection.*
- *The pinned certificate authority of the tunnel server has expired or is
  not yet valid, so frpc cannot log in.*
- *frpc could not log in to the tunnel server with the pinned certificate
  authority.* (state `login_failed` with a pinned certificate authority)
- *frpc could not log in to the tunnel server.* (state `login_failed`
  without one)
- *frpc cannot reach the tunnel server; it keeps retrying.* (state
  `unreachable`)
- *frpc is running although this device is not paired. Restart the app to
  stop it.*
- *Open the LinumIQ Tunnel app's panel in Home Assistant for the details.* (always last when there is a message)

The panel shows the details (frpc's error text, the invalid value) to
administrators only; the status document does not, because the integration
shows `messages` as an attribute of its problem entity, which every user of
your Home Assistant can read, and frpc's error text comes from outside (the
tunnel server, or frpc itself).

**What it never contains:** no token (tunnel token, device token, the
endpoint's own token, the panel's CSRF token), no pairing or user code, no
e-mail address (not even the masked one the panel shows), no option value
and no text from frpc or the tunnel server - `messages` are the fixed
sentences above, and the app drops any other text before it sends the
document. `subdomain` and `public_url` are the only values from your
pairing.

**Who can read it, and how that is enforced:**

- Only Home Assistant Core, at the address it connects from on the
  Supervisor's internal network (`172.30.32.1`), decided from the TCP
  connection - never from a header (the panel's web server runs with
  `--no-proxy-headers`, so `X-Forwarded-For`, `Forwarded` or `X-Real-IP`
  cannot change the address). Other apps that run on the host network
  connect from the same address: the token is what tells Core apart.
- Only with the header `Authorization: Bearer <token>`. The token is 32
  random bytes the app creates at its first start in
  `/data/integration_token` (mode 600, root only - the user `frpc` cannot
  read it); it is never logged and never shown in the panel. It stays the
  same across restarts, updates and backups (see
  [Backups and restore](#backups-and-restore)); only a new installation of
  the app, or a damaged file, makes the app create a new one, which it then
  announces. It gives read access to this status document and to nothing
  else.
- At every start the panel announces the endpoint to the Supervisor
  (`POST http://supervisor/discovery`: service `linumiq_tunnel`, the app's
  host name on the internal network, port 8099 and the token; retried with a
  growing pause until the Supervisor takes it). The Supervisor accepts the
  message because `config.yaml` lists `discovery: [linumiq_tunnel]`. Only
  Home Assistant Core receives it (the Supervisor pushes it to Core, and
  only Core may read discovery messages from the Supervisor), and Core
  passes it to the LinumIQ Tunnel integration. The Supervisor removes the
  message when the app is uninstalled. No further Supervisor permission is
  involved. Without the integration, Core has no integration to pass the
  message to and logs an error each time it gets the message - at its own
  start and after each start of the app (see
  [Troubleshooting](#troubleshooting)); the app is not affected.
- The panel and the status endpoint do not mix. A path below
  `/integration/` is decided by its own rules - the address above, then the
  token (401 without or with a wrong one), then the path (404 for an unknown
  one), then the method (405 for anything but `GET` and `HEAD`), each with a
  short text and a log line naming address and path, never the header's
  value - and never reaches the panel's rules; every other path is decided
  by the panel's rules, which also refuse every address the status endpoint
  answers (`INTEGRATION_CLIENTS`). So the ingress proxy cannot read the
  status (403), and Core's address cannot use the panel (403) - even if both
  lists named the same address. The decision
  is taken on the path as the router sees it (repeated leading slashes
  collapsed first), and the status handler itself answers only a request
  that passed this check.

## Security notes

- **Not end-to-end encrypted.** HTTPS for your public address ends at
  LinumIQ's server, not at your Home Assistant (see
  [Where HTTPS ends](#where-https-ends)).
- **Ingress only.** The panel answers only the Supervisor's ingress proxy
  (172.30.32.2), decided from the TCP peer address - never from `Host`,
  `X-Forwarded-*` (its web server runs with `--no-proxy-headers`; the tests
  check that flag) or the request path (2.1.x exempted `/_health`, which a
  crafted `Host` header could abuse to reach every endpoint from another
  container: Starlette GHSA-86qp-5c8j-p5mr). Static files and unknown paths
  are behind the same check. Since 2.2.0 not even loopback is accepted, so no
  process inside the app container - in particular the unprivileged frpc
  user - can drive the panel through `127.0.0.1:8099`. (`ALLOWED_INGRESS_IPS`
  exists only for running the image outside Supervisor, e.g. the E2E harness;
  the container environment cannot be set under Supervisor.) The one other
  thing on the port is the read-only status endpoint below `/integration/`,
  which answers only Home Assistant Core with its token and which the
  ingress proxy cannot reach (see
  [Status for the companion integration](#status-for-the-companion-integration);
  `INTEGRATION_CLIENTS` replaces Core's address outside Supervisor, like
  `ALLOWED_INGRESS_IPS`).
- **CSRF.** Every state-changing request (pairing, refresh, subdomain change,
  unpair) must come from the panel page itself, so another web site cannot
  make your browser unpair or re-pair the app. The panel creates a random
  token at every start and puts it into its forms (the pairing page's status
  check sends it as the `X-CSRF-Token` header); other web sites cannot read
  it. A request without the token is accepted only when the browser reports
  it as same-origin: `Sec-Fetch-Site: same-origin`, or - when the browser
  sends no Fetch Metadata - an `Origin` that names the requested host (`Host`
  or the first `X-Forwarded-Host`). The token is what makes the panel work
  over plain `http://`: Home Assistant serves its pages with
  `Referrer-Policy: no-referrer`, so browsers send `Origin: null` with a
  form, and over `http://` they send no `Sec-Fetch-Site` either. Scripts that
  drive the panel (e.g. the E2E harness) send `Sec-Fetch-Site: same-origin`
  or the form token from the page (hidden field `_csrf`).
- **Pairing codes.** The pairing code is a short-lived approval credential:
  it is shown only in the panel page - never in a URL (browser history,
  access logs) or the app log. Approve a code only on `app.linumiq.net`
  (your `app_base`), signed in to your own account, and only if you started
  that pairing yourself; never approve a code someone else sent you. The
  panel shows the masked e-mail of the account the device is paired with.
- **Least privilege.** frpc runs as an unprivileged user with a scrubbed
  environment; the AppArmor profile (`apparmor.txt`) allows only the files,
  programs, capabilities (`chown`, `fowner`, `kill`, `setgid`, `setuid`) and
  signals the app needs; no host folders are mapped.
- **frpc never sees the app's Supervisor API token.** Supervisor gives
  every app a token for its API (`SUPERVISOR_TOKEN`, also as
  `HASSIO_TOKEN`); this app uses it only to read Home Assistant's port
  (panel and renderer) and to announce the status endpoint for the companion
  integration (panel), both running as root. The token is kept from
  the user `frpc` in two ways:
  - frpc's process environment is scrubbed (`PATH`, `HOME` and `TZ` only);
  - s6-overlay keeps the app's whole environment, the token included, as
    one file per variable in `/run/s6/container_environment`. That directory
    is made root-only (mode 700) by the start-up step `frp-init` before frpc
    or the panel start, and the app does not start if that fails. Up to
    2.3.0 the directory was readable by every user, so code running as
    `frpc` could have read the token there and changed the app's own
    options with it.

  The E2E harness and the AppArmor smoke test check this as user `frpc`:
  the token file cannot be opened, and no file that user can read (under
  `/run`, `/tmp`, `/data` and, outside the AppArmor profile, `/etc`) holds the
  Supervisor token, the device token or the status endpoint's token.
- **No template injection into frpc.** frpc expands Go template actions such
  as `{{ .Envs.NAME }}` anywhere in its configuration file. The tunnel token
  must consist of `A-Z a-z 0-9 . _ ~ -` (8-256 characters), host names and
  domains of DNS characters, and the renderer refuses `{{`, `}}` and
  backticks in every field and in the finished file - so a malicious or
  compromised backend cannot make frpc send environment variables to frps.
  frpc's environment contains nothing secret anyway.

- **Untrusted pairing data.** Everything the backend returns from
  `POST /api/device/code` is validated before it is stored or shown in the
  ingress page: `user_code` must be `XXXX-XXXX` (A-Z, 0-9); `device_code`
  16-512 URL-safe characters (`A-Z a-z 0-9 . _ ~ -`); `interval` an integer
  1-60 s and `expires_in` an integer 1-3600 s (defaults 5 / 600 when
  omitted); `verification_uri` / `verification_uri_complete` must consist of
  RFC 3986 characters, use `https` (`http` only when `app_base` itself is an
  `http` development URL), carry no user info, and their host must equal
  `app_base`'s host. Anything else rejects the pairing with
  *"Pairing rejected: the server sent an invalid pairing response (...)"*.
  The page escapes every value (Jinja autoescape, nothing is marked safe) and
  embeds the polling interval in JavaScript only through `tojson`.
- **Tokens.** The device token and the tunnel token are never logged, never
  returned by the panel and never part of an error message: the LinumIQ
  server's error texts (and the connection errors of a request to it) are
  reduced to one printable line (CR/LF, control and bidi characters
  removed, at most 160-300 characters), and every token the app knows - the
  tunnel token, the device token, the device code of a pairing in progress,
  the integration token and the panel's CSRF token - is replaced by
  `<redacted>` first, then the text is cut, so no part of a token survives
  the cut, even if the server echoed one. frpc's own output reaches the app
  log with the tunnel and device tokens replaced by `<redacted>` as well. An
  invalid URL option (`app_base`, `api_base`) is named in the error, but
  its value is not repeated (a token or a password can sit in it); nor is
  any other option value that contains an `@`. The panel
  never follows HTTP redirects, so the device token is only ever sent to
  `app_base`; a malformed device token is refused instead of being sent.
  Backend responses larger than 256 KiB are rejected.
- **frpc only runs from a valid pairing.** The frpc service starts frpc only
  when the renderer has just read a valid pairing from `/data/frp-state.json`
  (exit 0). Without one (no, corrupt or incomplete state) a leftover
  `/data/frpc.toml` is deleted and the service waits. The panel and the
  renderer share a lock file (`/data/.frp-state.lock`). **Unpair** removes the
  state file first, stops frpc and waits for it, then removes `frpc.toml`,
  and finally revokes the device token server-side; if the server does not
  confirm the revocation, the panel says so (local data is removed anyway).
  The panel always shows the real frpc status and warns if frpc runs while
  the device is not paired.
- **Supply chain.** The image is built by the repository's publish workflow
  on GitHub Actions and pulled from GHCR (see "Maintainers: publishing the
  app"). The
  `frpc` binary is downloaded from the official
  fatedier/frp release and verified against a SHA-256 pinned per
  architecture in the `Dockerfile`; the build fails on a mismatch. The panel's
  Python dependencies (Starlette, uvicorn, Jinja2, python-multipart and their
  dependencies - no FastAPI/pydantic since 2.2.0) are pinned with hashes in
  `requirements.txt` and installed with `pip --require-hashes
  --only-binary=:all:` into a virtualenv; pip itself is not part of the image.

## Troubleshooting

- **Pairing link doesn't open**: The link opens `app.linumiq.net` (or your
  `app_base`). Make sure your browser has internet access. If you're on a
  restricted network, type the verification URL manually.
- **"authorization_pending" for a long time**: The pairing code expires
  after ten minutes. Click **Restart Pairing** to get a fresh code.
- **"Choose a subdomain" after approving**: your account has no tunnel yet.
  Pick a subdomain in the panel. If the server rejects it (for example
  `'<name>' is reserved` or already taken), the panel shows the server's
  reason - choose another one.
- **Backend not reachable during pairing**: the panel keeps polling and
  recovers automatically. If the device was approved but the tunnel could not
  be fetched, click **Refresh**.
- **Public URL returns 502**: Home Assistant Core is not reachable at
  `local_host:local_port` from inside the app container. The panel's
  *Forwarding* row and the log (`local=...:<port> (port from ...)`) show what
  the tunnel uses. `homeassistant` works on the Supervisor network. The port
  is Home Assistant's own port as the Supervisor reports it (80 on new Home
  Assistant OS installations since 2026.8, otherwise usually 8123); if the
  log says `Cannot read Home Assistant's port from the Supervisor API ...;
  using local_port 8123` while Home Assistant listens elsewhere, or if a
  `local_port` option is set to an old value, set `local_port` to Home
  Assistant's port (**Settings > System > Network**) or clear the option.
  For other setups set the advanced overrides. If Home Assistant itself
  serves HTTPS (an `ssl_certificate` in its configuration), the tunnel
  cannot forward to it (frpc forwards plain HTTP).
- **"certificate verify failed", "x509: certificate signed by unknown
  authority" or "x509: certificate is valid for ..., not ..." in the log**:
  frpc refused the tunnel server because its certificate does not match the
  pinned CA / `server_name`. Most often the LinumIQ server has rotated its
  certificate authority: click **Refresh tunnel config** to fetch the current
  one. If the panel also shows *"The LinumIQ server no longer sends the tunnel
  server's certificate authority"*, the server side is being changed - wait
  and refresh again, or contact support. If you set `server_addr` to a
  different (e.g. development) frps, its certificate must still be issued by
  the CA of the server you paired with; for a development frps without it set
  `verify_server: false` temporarily. Never turn verification off because of
  this error on a production installation without knowing why it happened -
  it is exactly what an attacker in your network would cause.
- **Yellow "Tunnel server not fully verified" banner**: the server provided no
  CA (older server), verification is switched off (`verify_server: false`),
  the server sent an unusable CA (the last valid one stays pinned), or frpc
  cannot reach the tunnel server - the banner says which. Click **Refresh
  tunnel config** once the server provides a (new) CA.
- **Red "Tunnel server verification failed" banner**: either frpc could not
  log in with the pinned CA (the banner shows frpc's error; the app
  re-fetches the configuration automatically after repeated failures - or
  click **Refresh tunnel config**), the pinned CA has expired, or **frpc is
  not started** because no valid CA is known although the server requires
  verification (log: `frpc is NOT started: no valid certificate authority for
  the tunnel server`). Click **Refresh tunnel config**; if the server still
  sends no valid CA, contact LinumIQ support. `verify_server: false` would
  start frpc without verification - only do that if you know why the CA is
  missing.
- **"Tunnel server: waiting for frpc to log in with it"**: the CA is pinned,
  but frpc has not logged in with the current configuration yet (just
  started, or the tunnel server is unreachable). The row turns into
  "certificate verified" with the first successful login.
- **"Paired with" shows an e-mail address that is not yours**: the device was
  approved by another account (for example after you approved a code someone
  sent you). Click **Unpair** immediately and pair again.
- **App unpaired after restoring a backup**: expected - pairing data is not
  included in backups. Pair again (see [Backups and restore](#backups-and-restore)).
- **"Forbidden: cross-site request. Reload the panel and try again."**: a
  button's request carried neither the panel's token nor a same-origin signal
  from the browser. Usually the page was opened before the app restarted
  (the token changes with every start): reload the panel (or the browser
  page) and try again, and open the panel through Home Assistant (**Open
  Web UI** on the app's page, **Visit** on the integration's service page,
  or the sidebar entry while **Show in sidebar** is on). Versions 2.2.0 to
  2.4.0 refused every button when Home Assistant was opened over plain `http://`
  (for example `http://homeassistant.local:8123` or an IP address): update
  to 2.4.1. The app log names what the refused request carried, e.g.
  `Rejecting cross-site POST //pair/start: sec-fetch-site=absent origin=null host=... x-forwarded-host=... x-forwarded-proto=http token=wrong`
  (`token=absent|wrong|too-large`; token values are never logged) - include
  that line when you report the problem. Scripts must send
  `Sec-Fetch-Site: same-origin` or the form token (hidden field `_csrf` of
  the page).
- **frpc keeps reconnecting / "login to the server failed"**: check
  connectivity to the frps endpoint shown in the panel ("Tunnel server") and
  in the log line `frpc.toml rendered: server=...`. If the token was rotated
  (e.g. the subdomain was renamed in the dashboard), click **Refresh tunnel
  config**; if the device was revoked, **Unpair** and pair again.
- **Wrong public domain or port after a server change**: click **Refresh
  tunnel config** (or restart the app), and make sure no stale advanced
  override (`server_addr`, `server_port`, `domain_base`) is set - an
  explicitly set option always wins over the server value.
- **App does not start after upgrading with `log_level: warn`**: select
  `warning` instead (`warn` is not a valid base-image level). See
  [Upgrading from 2.0.x](#upgrading-from-20x) for the other options whose
  accepted values became stricter.
- **"Invalid app configuration" banner**: an option failed the app's
  validation and is ignored (see [Validation of options](#validation-of-options)).
  Correct it in the Configuration tab and restart the app.
- **"Pairing rejected: the server sent an invalid pairing response"**: the
  backend's answer failed validation (see [Security notes](#security-notes)).
  Most often the verification link points to a different host than
  `app_base` - e.g. a development dashboard whose public URL setting differs
  from the URL configured as `app_base`. Use the dashboard's public URL as
  `app_base`.
- **"... answered with a redirect; redirects are not followed"**: `app_base`
  is not the final URL of the dashboard (for example `http://` instead of
  `https://`). Set it to the URL the redirect points to.
- **"Device unpaired locally ... the server did not confirm that the device
  token was revoked"**: the tunnel is stopped and all local pairing data is
  gone, but the backend could not be reached or refused the revocation. The
  token can no longer be used by this app; remove the device in your
  LinumIQ account if the problem persists.
- **The companion integration shows the app as stopped or unavailable,
  or its entities are unavailable**: the integration reads the status from
  the app (see [Status for the companion integration](#status-for-the-companion-integration)).
  Make sure the app is started. The app log shows whether the announcement
  to the Supervisor worked (`Announced to the Supervisor for discovery by
  the linumiq_tunnel integration`, or one line per failed attempt) and every
  refused status request (`Integration API: refused GET ... from <address>
  (<status> ...)`): `401` after a new token is picked up by the integration
  by itself; `403` from an address other than `172.30.32.1` means something
  other than Home Assistant Core tried to read the status.
- **The integration's setup stopped before it finished** (the app is
  installed but does not run, or **Settings > Devices & services** does
  not list LinumIQ Tunnel, or lists it only as discovered): the setup's
  dialog was closed, or the browser lost its connection to Home Assistant
  (a closed tab, a phone that went to sleep), before the setup had
  finished. Home Assistant takes a setup to its next step only while its
  dialog is open: a download or a start that is under way still finishes,
  but what follows it does not happen (after the download nothing starts
  the app, and nothing adds the service). Close the old dialog first if it
  is still open somewhere (on another device, or one that still shows the
  download), then start the setup again: **Set up** on the integration's
  page in the Marketplace, **Add** where Home Assistant shows LinumIQ
  Tunnel as discovered, or **Settings > Devices & services > Add
  integration > LinumIQ Tunnel**. It continues from the state the app is
  in: while the download still runs it asks you to confirm again and then
  waits for it, it starts an installed app, and it adds a running app as
  soon as the app has announced itself (it waits up to a minute for that).
- **`Cannot find integration linumiq_tunnel` in Home Assistant's log**,
  often followed by `Error doing job: Task exception was never retrieved`
  for the same cause (`UnknownHandler`, from `IntegrationNotFound`): the
  app announces its status endpoint for the companion integration, and the
  integration is not installed. Home Assistant logs this each time it
  starts while the app runs, and each time the app starts while Home
  Assistant runs. It does no harm: nothing is set up or left behind, and
  the tunnel works without the integration. It stops once the integration
  is installed (see [Installation](#installation)).

## Running outside Home Assistant (E2E tests)

`tests/e2e/run.sh` builds the image, runs it without Supervisor against a
LinumIQ stack, pairs it through the panel's HTTP endpoints and checks the
whole path up to the public URL. See [tests/e2e/README.md](tests/e2e/README.md).
Unit tests: `python3 -m unittest discover -s linumiq-tunnel/tests/unit` (the
panel tests are skipped unless the dependencies from `requirements.txt` are
installed); CI runs them with the pinned dependencies on the host and inside
the freshly built amd64 image against the installed code, and boots the image
under the AppArmor profile (`tests/apparmor-smoke.sh`, fails on any denial).
See the tests README for the commands.

## Maintainers: Python dependencies

`requirements.in` lists the panel's direct dependencies (with the security
minimums); `requirements.txt` is generated from it with hashes by
`pip-compile` in the image's Python version (base image 21.0.11: Alpine 3.24,
CPython 3.14) - the command is in the header of `requirements.in`. The image
build fails if a downloaded wheel does not match its hash.

## Maintainers: publishing the app

The app and the companion integration carry one version number: `version:`
in `config.yaml` and `version` in the integration's `manifest.json`
(`custom_components/linumiq_tunnel/`) are always equal, and CI fails when
they differ. Each version is a GitHub release tagged `v<version>`, which
the Marketplace installs as the integration. Once the version's images are
published, the tag is pushed first and checked by CI, and the release is
created from it afterwards. `CHANGELOG.md` holds the release notes of both
parts. When a push to `main` names a version that is not in GHCR yet and
the whole CI of that push has passed, the repository's publish workflow
(the reusable `app-publish.yml` of `LinumIQ/ha-shared`, built with the
composable actions of `home-assistant/builder`) builds again and pushes

- `ghcr.io/linumiq/amd64-app-linumiq-tunnel:<version>` and
  `ghcr.io/linumiq/aarch64-app-linumiq-tunnel:<version>`, and
- the multi-architecture image `ghcr.io/linumiq/app-linumiq-tunnel:<version>`
  (also as `latest`), which `config.yaml` names (`image:`), so the Supervisor
  pulls it instead of building the `Dockerfile` on the user's device.

A version that is in GHCR is never pushed again: a change users should get
needs a new version and its `CHANGELOG.md` entry. The app store offers the
new version as soon as it is on `main`, but its image follows only after
the whole CI (both architectures with the image tests) and the second
build, and not at all while CI on `main` stays red; an update tried in that
window fails and works afterwards. A commit that `main` has moved past
(another version) publishes nothing. The procedure, including a retry and an
interrupted run, is in the repository's `AGENTS.md`, "Releasing". Check
that a version is there with
`docker manifest inspect ghcr.io/linumiq/app-linumiq-tunnel:<version>`.

The three GHCR packages (`app-linumiq-tunnel`, `amd64-app-linumiq-tunnel`,
`aarch64-app-linumiq-tunnel`) are public: the Supervisor pulls anonymously,
so a private package would fail every installation and update with an image
pull error. The images are signed with cosign; `AGENTS.md`, "Releasing",
has the command that verifies a signature.

The `Dockerfile` pins the base image (`BUILD_FROM`, default
`ghcr.io/hassio-addons/base:21.0.11`) and the image labels: name,
description and URL are `config.yaml`'s `name`, `description` and `url`,
exactly as the publish workflow sets them (a unit test compares the two
files), so a local build by the Supervisor and the test builds carry the
same labels as the published image except the two only the publishing
workflow adds, `org.opencontainers.image.created` and
`org.opencontainers.image.revision` (the build time and the git commit).
Build arguments: `BUILD_ARCH` (required, `amd64` or `aarch64`: it selects
the `frpc` download), optional `BUILD_FROM`, and `BUILD_VERSION` for the
labels only; the workflow and the Supervisor pass `BUILD_ARCH` and
`BUILD_VERSION`. There is no `build.yaml`.

The older versions (**FRP Tunnel**) came from `LinumIQ/ha-apps`. Versions
2.3.1 to 2.4.3 were published there as
`ghcr.io/linumiq/{arch}-addon-frp-tunnel:<version>`, each with a GitHub
release tagged `frp-tunnel-v<version>`; they stay there unchanged. Versions
before 2.3.1 had no published image and no release tag: Home Assistant
built them on the device.
