# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

From 3.0.2 on, this file covers the app and the integration, which carry
the same version number; the integration's earlier versions, 1.0.0 and
1.0.1, are described in the repository's GitHub releases.

## [3.2.0] - 2026-12-19

The integration no longer has switches or **Configure**: the app's own
page holds these settings. Everything else of the integration stays as it
was: the setup (which still switches on **Show in sidebar** when it
installs the app), the sensors and binary sensors, **Visit** and the
diagnostics. The app itself is unchanged: it carries the new number
because the app and the integration share one. No re-pairing needed.

### Removed

- **Integration: the five switches and Configure.** The switches **App**,
  **Start on boot**, **Watchdog**, **Auto update** and **Show in sidebar**
  on the service's page and the dialog **Configure** on the integration's
  entry, added in 3.1.0, are removed: they repeated the app's own page,
  and each setting now has one place instead of two. That page,
  **Settings > Apps > LinumIQ Tunnel**, has the options on its tab
  **Configuration**, and **Start**, **Stop**, **Start on boot**,
  **Watchdog**, **Auto update** and **Show in sidebar** on its tab
  **Info**. The settings themselves are unchanged: they were always the
  app's. The update removes the five switch entities from Home Assistant;
  there is nothing to do, unless an automation used one of them. For
  **App**, such an automation can use the actions **Start app** and **Stop
  app** of Home Assistant's Supervisor integration (`hassio.app_start`,
  `hassio.app_stop`) or that integration's start/stop switch for the app
  (disabled unless you enable it); the other four switches have no
  replacement entity, so an automation that still names one of them
  refers to an entity that no longer exists: take that step out. DOCS.md,
  "The app's page: settings and start".

### Changed

- **Integration: the setup's closing text links to the app's page.**
  Besides the link to the panel, it names **Settings > Apps > LinumIQ
  Tunnel** and links to the tabs **Configuration** (the settings) and
  **Info** (**Start on boot**, **Watchdog**, **Auto update**, **Show in
  sidebar**).
- **Documentation.** The README explains why the product has two parts,
  an app and an integration (section "Why an app and an integration?"),
  and where the panel, the settings and the start behaviour are.
- **What the update asks of you.** The Marketplace offers the integration's
  update; after it, Home Assistant asks for a restart. The app's update
  comes as usual through **Settings > Apps**. Existing installations keep
  their settings and their pairing.

## [3.1.0] - 2026-12-19

The integration starts, opens and configures the app. The app itself is
unchanged: it carries the new number because the app and the integration
share one. No re-pairing needed.

### Added

- **Integration: five switches.** The service's page (**Settings > Devices
  & services > LinumIQ Tunnel**, then the service **LinumIQ Tunnel**) has
  them in its card **Configuration**: **App** starts and stops the app, and
  **Start on boot**, **Watchdog**, **Auto update** and **Show in sidebar**
  are the switches of the app's own page, with the same values. With
  **Start on boot** on, the Supervisor starts the app when the host starts;
  off, the app runs only once it is started. With **Watchdog** on, the
  Supervisor restarts the app after a crash. As on the app's page, only
  administrators change them; an automation can as well. A change made on
  the app's page shows within 30 seconds. **App** off stops the tunnel: a
  browser that reaches Home Assistant through it loses the connection and
  cannot switch the app on again that way.
- **Integration: Configure.** The cog **Configure** on the integration's
  entry (**Settings > Devices & services > LinumIQ Tunnel**) opens the
  app's settings in one form: **Logs** (the log level) and the four start
  settings under **Start and sidebar**, and, under **More settings**,
  options of a newer app that this version of the integration does not
  arrange yet. The overrides for development and testing are only on the
  app's own page; the form keeps them as they are. The form is built from
  the installed app's own description of its options, so it offers what
  that app accepts. Saving has the Supervisor check the values first. With
  **Restart the app after saving** (on by default, shown while the app
  runs) a changed option restarts the app (the tunnel is down while it
  restarts), and the dialog waits until it runs again. The app's own
  **Configuration** tab stays and shows the same values. Configure, like
  every integration's settings, is for administrators.

### Changed

- **Integration: the setup puts the panel in the sidebar.** When the setup
  installs the app itself, it switches on **Show in sidebar**, so the
  app's panel appears in the sidebar as **LinumIQ Tunnel**; the
  confirmation says so. The setup's closing text links to the panel
  (**Open the web interface**) and names **Visit** and **Configure**. An
  app that was installed before is left as it is: the setup only connects
  to it and does not change its sidebar setting.
- **What the update asks of you.** The Marketplace offers the integration's
  update; after it, Home Assistant asks for a restart. The app's update
  comes as usual through **Settings > Apps**. Existing installations keep
  their settings and their pairing, and **Show in sidebar** is not changed
  for them: switch it on with the new switch if you want the sidebar
  entry.

### Fixed

- **Integration: no option values in error messages.** The integrations'
  shared code removes the values from every message about refused app
  options (the Supervisor's message repeats them, passwords included)
  before it shows or logs it. This integration's setup sets no options,
  but its start showed the Supervisor's message as it came: when the
  Supervisor refuses to start the app because of its stored options (an
  unknown `!secret` reference, a value the app no longer accepts), that
  message lists all of them. It is now cut before the values as well.

## [3.0.2] - 2026-12-18

Documentation and dependency update. The app's own code is unchanged; no
re-pairing needed.

### Changed

- **Documentation: where HTTPS ends.** The documentation now says plainly
  that HTTPS for `https://<subdomain>.linumiq.net` ends at LinumIQ's
  server, not at your Home Assistant: the connection between your browser
  and Home Assistant is not end-to-end encrypted, and everything you
  exchange with Home Assistant through that address is readable on
  LinumIQ's server. DOCS.md, "Where HTTPS ends", shows the three steps of a
  request and which of them are encrypted.
- **The integration carries the app's version number.** From this version
  on, the integration **LinumIQ Tunnel** has the same version as the app:
  3.0.2 (before: 1.0.1). Its code is unchanged. The Marketplace offers it
  as an update; after the update, Home Assistant asks for a restart. Each
  version is a GitHub release `v<version>` of the repository from now on,
  and the Marketplace offers each one as an update of the integration, also
  when only the app changed.
- **uvicorn 0.55.0** (was 0.54.0), the panel's web server. The lines it
  writes per request (only with `log_level: debug` or `trace`) now show the
  path as the client sent it, for example `/one%2Ftwo` where they showed
  `/one/two`. Nothing else in it reaches the panel, which runs uvicorn as a
  single process with h11 for HTTP/1.1, without WebSockets or HTTP/2.

## [3.0.1] - 2026-12-08

### Changed

- **A quiet app log.** The panel's web server no longer writes one line per
  request. The companion integration reads the status every 30 seconds, and
  with 3.0.0 those lines (`"GET /integration/v1/status HTTP/1.1" 200 OK`)
  pushed everything else out of the app log. The lines are back with
  `log_level: debug` or `trace`. What the panel logs itself is unchanged:
  pairing, the tunnel's state and refused requests.

## [3.0.0] - 2026-12-08

Versions up to 2.4.3 were **FRP Tunnel** (slug `frp_tunnel`) from the
repository `https://github.com/LinumIQ/ha-apps` (app ID
`2644ca2c_frp_tunnel`). Versions 2.3.1 to 2.4.3 were published there as
images `ghcr.io/linumiq/{arch}-addon-frp-tunnel` with GitHub releases
`frp-tunnel-v<version>`; earlier versions were built on the device and have
neither. Their entries below are kept as they were written, including the
word "add-on" Home Assistant used then.

**A new app for Home Assistant.** This version is not offered as an update
of FRP Tunnel: it is a new app from a new repository with a new app ID
(`f3650166_linumiq_tunnel`), and nothing moves over by itself. Unpair the
old app first (that revokes its device token), uninstall it, install
LinumIQ Tunnel and pair again - your account keeps its subdomain and public
address. See "Moving from the old repository" in DOCS.md.

### Added

- **Status for the companion integration.** The panel's port serves
  `GET /integration/v1/status`, a read-only JSON document (`state` - one of
  `blocked`, `unpaired`, `pairing`, `no_tunnel`, `stopped`, `login_failed`,
  `unreachable`, `connecting`, `connected` -, `paired`, `connected`,
  `subdomain`, `public_url`, `tls_verified`, `problem` and up to five
  `messages`). `messages` are fixed sentences that name the problem and
  point to the panel - never frpc's or the tunnel server's text, an option
  value, a URL or an address - because the integration shows them to every
  user of Home Assistant; the panel keeps its detailed banners. The
  endpoint answers only Home Assistant Core's address on the Supervisor's
  network (`172.30.32.1`) with the bearer token from
  `/data/integration_token` (created at the first start, mode 600, never
  logged, kept in backups and across updates). It carries no token, no
  pairing code and no e-mail address. The ingress proxy cannot reach it,
  and Core's address cannot reach the panel (the panel refuses every
  address the endpoint answers, even one that is also an ingress address);
  the panel's CSRF check is unchanged.
- **Discovery.** At every start the panel announces the endpoint to the
  Supervisor (`POST /discovery`, service `linumiq_tunnel`: host, port 8099,
  token). Only Home Assistant Core receives it and passes it to the
  LinumIQ Tunnel integration; `config.yaml` lists
  `discovery: [linumiq_tunnel]`.

### Changed

- **Name and identity**: app name and panel title "LinumIQ Tunnel", slug
  `linumiq_tunnel`, repository `https://github.com/LinumIQ/ha-linumiq-tunnel`,
  AppArmor profile `linumiq_tunnel` (the Supervisor names it
  `f3650166_linumiq_tunnel`). Internal names stay (`frp-mgr`, `frpc`, the
  state files in `/data`).
- **Image**: `ghcr.io/linumiq/app-linumiq-tunnel` (multi-architecture; per
  architecture `ghcr.io/linumiq/{amd64,aarch64}-app-linumiq-tunnel`). App
  versions are published when a new version reaches `main`, without a
  GitHub release (the repository's releases are the integration's).
- **Build**: `build.yaml` is gone; the `Dockerfile` pins the base image
  (`ghcr.io/hassio-addons/base:21.0.11`, still overridable with
  `BUILD_FROM`) and the image labels (`io.hass.type` is `app`; name,
  description and URL equal `config.yaml`'s); the build time and the git
  commit (`org.opencontainers.image.created`, `.revision`) are set by the
  publish workflow.
- **Wording**: Home Assistant calls add-ons "apps" now; the panel, the log
  lines a user reads, the option descriptions and the documentation say
  "app".
- **User agent** of the panel's requests to the LinumIQ server:
  `linumiq-tunnel-app` (was `linumiq-frp-tunnel-addon`). The dashboard shows
  it when you approve a pairing; nothing else depends on it.

### Security

- **Tokens in frpc's output**: the tunnel token and the device token are
  replaced by `<redacted>` in frpc's lines in the app log and in the error
  the panel shows, and a long error is cut only after that, so no part of a
  token survives the cut (before, a token that straddled the cut could
  leave a fragment).
- **Tokens in the LinumIQ server's error texts**: should the server echo a
  token the app knows (tunnel token, device token, device code, the
  integration token, the panel's CSRF token), the panel and the log show
  `<redacted>` instead, also when the token straddles the cut (before, these
  texts were only cut).
- **Option errors**: an invalid `app_base` or `api_base`, and any invalid
  option value with an `@` in it, is no longer repeated in the panel or the
  log - a URL can carry a password.

## [2.4.3] - 2026-11-24

Security and dependency update. No re-pairing needed; the panel and the
tunnel work as before.

### Security

- **OpenSSL is updated with the image.** The add-on kept the base image's
  pinned OpenSSL (`libcrypto3`/`libssl3` 3.5.9-r0) even after Alpine had
  shipped a fixed one; it now installs Alpine's current version, 3.5.9-r1
  or newer (CVE-2026-88822, CVE-2026-88823, CVE-2026-95691, CVE-2026-95692,
  CVE-2026-107496: QUIC, AES-GCM-SIV and CMS - none of which the add-on
  uses for its HTTPS calls to the LinumIQ server).
- libexpat 2.10.0 (CVE-2026-113351, CVE-2026-115506, CVE-2026-117610,
  CVE-2026-118370: XML parsing) and libffi 3.8.1 (an upstream security
  release for calls made through libffi, e.g. GHSA-fq46-69xf-x5gf), both
  from Alpine: the add-on parses no XML and does not use Python's `ctypes`,
  the only user of libffi in the image.
- frpc 0.72.0 is built by upstream with Go 1.26.10 (0.71.1: Go 1.26.8),
  which fixes flaws in Go's standard library (net/http, crypto/tls,
  crypto/x509). None is on the path frpc uses here: a TLS client pinned to
  the LinumIQ certificate authority, without an HTTP server.

### Changed

- **frpc 0.72.0** (was 0.71.1): fixes a 100 % CPU loop after a tunnel
  session ends, a session close that could hang when the connection blocks
  on a write (which could also delay reconnecting), and a data race that
  could crash frpc while logging. Nothing changes in what the add-on writes
  to `frpc.toml`, in the certificate pinning (`trustedCaFile`; frpc's new
  `useSystemCa` option stays off) or in the log lines the panel evaluates.
  frp's compatibility policy covers frpc 0.72 with frps 0.64 - 0.80; the
  LinumIQ server runs frps 0.72.0.

| Component | 2.4.2 | 2.4.3 |
| --- | --- | --- |
| Base image `ghcr.io/hassio-addons/base` | 21.0.10 | 21.0.11 |
| Alpine | 3.24.3 | 3.24.4 |
| OpenSSL (`libcrypto3`/`libssl3`) * | 3.5.9-r0 | 3.5.9-r1 or newer |
| libexpat * | 2.9.0 | 2.10.0 or newer |
| libffi * | 3.5.2 | 3.8.1 or newer |
| tzdata | 2026e | 2026f |
| frpc (fatedier/frp) | 0.71.1 | 0.72.0 |
| python-multipart | 0.0.32 | 0.0.34 |
| anyio, click | 4.15.1, 8.5.0 | 4.16.0, 8.5.1 |
| CPython * | 3.14.10 | 3.14.10 or newer |
| Starlette, uvicorn, Jinja2 | 1.10.0, 0.54.0, 3.1.6 | unchanged |

\* From Alpine's package repository on the day the image is built: the
published image has the version shown or a newer one.

## [2.4.2] - 2026-10-29

### Changed

- **Buttons are blue in both modes, as on shop.linumiq.com**: the orange
  call-to-action button of the pairing panel is gone - "Start Pairing" and
  "Open pairing page" are blue like every other button. In dark mode the
  buttons use the shop's lighter blue (`#60A4FA`, white text) instead of
  Anchor Blue. Spark Orange stays for warnings. Nothing else changes; no
  re-pairing needed.

## [2.4.1] - 2026-10-28

Fixes the pairing panel's buttons when Home Assistant is opened over plain
`http://`. No re-pairing needed.

### Fixed

- **"Forbidden: cross-site request." on every button** of the panel ("Start
  Pairing", "Refresh tunnel config", "Unpair", the subdomain forms) when Home
  Assistant is opened over plain `http://` (for example
  `http://homeassistant.local:8123` or an IP address); the add-on log showed
  `Rejecting cross-site POST //pair/start`. Home Assistant serves its pages,
  the add-on panel included, with `Referrer-Policy: no-referrer`, under which
  browsers send `Origin: null` with a form, and over `http://` browsers send
  no `Sec-Fetch-Site` either - so the CSRF check added in 2.2.0 found no sign
  that the request came from the panel (over `https://` the browser's
  `Sec-Fetch-Site: same-origin` passed). The panel now puts a random token
  into its forms and the pairing page's status check (a new one at every
  start of the add-on) and accepts a request that carries it, whatever the
  browser or a proxy sends; the browser's own same-origin signals still
  count, and an `Origin` may also name the `X-Forwarded-Host` (a reverse
  proxy in front of Home Assistant that rewrites the Host). Requests from
  other web sites are still refused. The panel page is no longer stored by
  the browser, so it always carries the current token.
- A refused request now answers "Forbidden: cross-site request. Reload the
  panel and try again." (a page opened before the add-on restarted carries
  an outdated token), the pairing page shows that instead of retrying
  forever, and the add-on log names what the request carried
  (`sec-fetch-site=... origin=... host=... x-forwarded-host=...
  x-forwarded-proto=... token=absent|wrong|too-large`, never a token value).
  See DOCS.md, Troubleshooting.

## [2.4.0] - 2026-10-28

The pairing panel in the LinumIQ look. No re-pairing needed; the pairing
flow and everything the panel does are unchanged.

### Changed

- **LinumIQ look** for the pairing panel: the brand colours (Anchor Blue for
  buttons and links, Spark Orange for the one call to action of the pairing
  flow - "Start Pairing" and "Open pairing page" - and for warnings), the
  brand fonts Roboto (headings) and Inter (text), and a light and a dark mode
  that follow the device's light/dark setting (`prefers-color-scheme`). The
  header shows the add-on's mark instead of an emoji, the footer the LinumIQ
  logo (a link to linumiq.com, opens in a new tab). Fonts and logo are part
  of the add-on image (the fonts under the SIL Open Font License 1.1, see
  NOTICE): the panel loads nothing from other hosts, it works offline in the
  LAN.
- **Icon and logo**: the add-on shows an icon and a logo in the add-on store
  for the first time (the LinumIQ ring with the add-on's symbol, in the brand
  colours, for light and dark backgrounds).
- One source for the look of both LinumIQ add-ons: `shared/ui` in the
  repository (stylesheet, fonts, logo, page layout), copied into the add-on
  by `scripts/sync-shared.sh` and checked in CI. The panel's `static/style.css`
  is now `static/shared/linumiq.css` (shared) plus `static/app.css` (this
  add-on's own components), and `templates/index.html` extends the shared
  `templates/_layout.html`.
- Layout details: the values in the status card are no longer indented by
  the browser's default 40 px, status words ("unknown", "certificate not
  verified") keep the text size, the pairing code fits on narrow phones,
  every control has a focus ring in the brand blue, and the "connected" dot
  stands still and the spinner only fades when the system asks for reduced
  motion.

## [2.3.1] - 2026-10-28

Security fix. No re-pairing needed.

### Security

- **frpc can no longer read the add-on's Supervisor API token** (review
  2026-10-27, FRP-01, Medium). frpc runs as the unprivileged user `frpc`
  with a scrubbed process environment, but s6-overlay keeps the add-on's
  whole environment - `SUPERVISOR_TOKEN` and its legacy name `HASSIO_TOKEN`
  included - as files in `/run/s6/container_environment`, which every user
  could read. Code running as `frpc` (e.g. through a flaw in frpc) could have
  used the token to change the add-on's own options (such as `app_base`) and
  restart it, so that the next start sent the device token to another
  server. The 2.2.0 note "frpc runs with a scrubbed environment" held only
  for frpc's process environment. A new start-up step (s6 oneshot
  `frp-init`) now makes that directory root-only (mode 700) before frpc or
  the panel start; both depend on it, and the add-on does not start when it
  fails. The panel and the renderer (root) read the token as before. The E2E
  harness and the AppArmor smoke test check, as user `frpc`, that the token
  file cannot be opened and that no file this user can read holds the
  Supervisor token or the device token (everything else was already
  root-only: the state file, bashio's cache, the frpc status file, the
  environment of root processes). The image build fails if the oneshot is
  missing.

### Fixed

- The add-on's services now start after the base image's start-up steps
  (`dependencies.d/base`; review 2026-10-27, FRP-12). The banner no longer
  interleaves with the services' output, their own log lines follow the
  configured log level, and when a start-up step of the base image fails,
  frpc and the panel are not started at all.

### Changed

- Repository: a GitHub release tagged `frp-tunnel-v<version>` builds and
  publishes this add-on only, and a version that is already in GHCR is never
  pushed again (see "Releases" in the repository README).
- **Prebuilt image** (added on 2026-10-28, after the `frp-tunnel-v2.3.1`
  release had published the 2.3.1 images; the add-on itself is unchanged):
  `config.yaml` sets `image: "ghcr.io/linumiq/{arch}-addon-frp-tunnel"`, so
  Home Assistant downloads the add-on image built by the repository's Builder
  workflow instead of building it on your device (no more download of frpc
  and the Python packages and no image build during install/update). Every
  later version is published as a release before it is offered as an update.

## [2.3.0] - 2026-10-27

The tunnel follows Home Assistant's own port (port 80 on new Home Assistant
OS installations since 2026.8), plus a dependency update. No re-pairing
needed.

### Changed

- **`local_port` follows Home Assistant's port.** Home Assistant 2026.8
  serves Home Assistant on port 80 on *new* Home Assistant OS installations
  (existing ones keep their port, configurable under Settings > System >
  Network); the built-in 8123 made the tunnel answer 502 there. While the
  `local_port` option is not set and `local_host` is the default
  `homeassistant`, the add-on now asks the Supervisor for Home Assistant's
  port (`GET http://supervisor/core/info`, `data.port`) - in the renderer on
  every frpc start and in the panel (cached for 5 minutes, 1 minute after a
  failure). Precedence: `local_port` option > Supervisor value > 8123 (when
  the API is unavailable; a warning is logged). The log names the origin
  (`local=homeassistant:80 (port from supervisor)`), and so does the panel's
  *Forwarding* row. Installations that set `local_port` explicitly are
  unchanged.
- The add-on declares **`hassio_api: true`** (role `default`: read-only
  `*/info` endpoints of the Supervisor API) - needed for `/core/info`. The
  token is sent only to `http://supervisor` (no proxy, no redirects, answer
  size-limited) and never logged; frpc still runs without it.

Dependencies:

| Component | 2.2.0 | 2.3.0 |
| --- | --- | --- |
| Base image `ghcr.io/hassio-addons/base` | 20.1.0 | 21.0.10 |
| Alpine | 3.23.4 | 3.24.3 |
| CPython (panel virtualenv) | 3.12.15 | 3.14.8 |
| OpenSSL (`libcrypto3`/`libssl3`) | 3.5.6 | 3.5.9 |
| s6-overlay | 3.2.2.0 | 3.2.3.2 |
| frpc (fatedier/frp) | 0.65.0 | 0.71.1 |
| Starlette | 1.7.0 | 1.10.0 |
| uvicorn | 0.54.0 | 0.54.0 (latest) |
| MarkupSafe | 3.0.3 | 3.0.4 |
| python-multipart, Jinja2 | 0.0.32, 3.1.6 | unchanged (latest) |

- **frpc 0.71.1.** No change in what the add-on writes to `frpc.toml`, in
  `frpc -c` / `frpc verify`, or in the log lines the panel evaluates
  (`login to server success`, `connect to server error: ...`,
  `start proxy success`). frpc keeps the default wire protocol `v1`; frp's
  compatibility policy (since 0.69) covers frpc 0.71 with frps 0.63 - 0.79,
  and the E2E run against the LinumIQ server's frps 0.65.0 passed (TLS
  verification with the pinned CA included). Upstream fixes include a
  deadlock when a connection is closed (0.66.0) and control connections that
  got stuck after a write failure and blocked reconnecting (0.71.1);
  duplicate proxy names in a config file are now an error (0.70.0).
- **Starlette 1.10.0** (1.8: Python >= 3.11; 1.9: `request.url` percent-encodes
  `?`, `#`, `\` and a leading `//` of the path; 1.10: form parsing fixes).
  The panel is unaffected: its ingress guard decides from the TCP peer only.
- **s6-overlay 3.2.3.2** (base image 21): the add-on's services are now
  listed in the `user` bundle under `/etc/s6-overlay/user-bundles.d` instead
  of `/etc/s6-overlay/s6-rc.d/user`. With the old location the new
  s6-overlay rewrites the bundle at every start, which the add-on's AppArmor
  profile denies - the add-on would not have started under Supervisor. The
  image build now fails on a base image without `user-bundles.d`.
- `requirements.txt` is locked with CPython 3.14 (all wheels of each pinned
  version, so x86_64 and aarch64 are covered).
- Repository: CI runs on Python 3.14 and builds with base 21.0.10; GitHub
  Actions updated (checkout v7.0.1, setup-python v7.1.0, hadolint-action
  v3.5.0 = hadolint 2.15.1, `frenck/action-app-linter` v2.21.1 - the renamed
  add-on linter); the Builder workflow runs the last Home Assistant builder
  image, 2026.03.2 (pinned by digest).

## [2.2.0] - 2026-10-13

Security release (platform audit 2026-10-12: H4, M3, M4, add-on lows; add-on
review 2026-10-13: M-2, L-6, L-8 to L-11).

### Breaking - what a 2.1.x user must know

- **The tunnel server's certificate is verified** (new advanced option
  `verify_server`, on by default). With a LinumIQ server that provides its
  certificate authority (contract v2.2) nothing needs to be done - the CA is
  pinned on the next start or **Refresh tunnel config**. If frpc then logs
  `certificate verify failed` / `x509: ...`, see DOCS.md, Troubleshooting.
  Only an explicit `verify_server: false` disables verification.
- **Verification fails closed.** Once the server has sent a CA, frpc is never
  started unverified: if the pinned CA no longer passes validation, the last
  valid one (`/data/frps-ca.pem`) is used, and without any valid CA frpc is
  not started at all (red banner in the panel; **Refresh tunnel config**
  fetches the current CA).
- **The tunnel token must be URL-safe** (`A-Z a-z 0-9 . _ ~ -`, 8-256
  characters). A token with other characters (or a server sending one) is
  treated as "not paired"; **Refresh tunnel config** fetches a new one. Tokens
  issued by the LinumIQ server (hex) are unaffected.
- **Pairing data is excluded from Home Assistant backups** (`backup_exclude`):
  the state file with the device and tunnel tokens, `frpc.toml`, the pinned CA
  and a pairing in progress. A restored backup starts **unpaired** - pair
  again and remove the old device in your LinumIQ account.
- Requests that change state (pairing, refresh, subdomain change, unpair) must
  be same-origin. Nothing changes in the Home Assistant UI; scripts that call
  the panel must send `Sec-Fetch-Site: same-origin`.
- The panel answers only the Supervisor's ingress proxy (172.30.32.2) by
  default - no longer loopback. Tooling inside the container (outside
  Supervisor) must set `ALLOWED_INGRESS_IPS` explicitly.
- `frpc.toml` is now `root:frpc` mode 640 (frpc runs as the unprivileged user
  `frpc`); the unused `addon_config` folder mapping was removed.
- Upgrading from 2.0.x: the notes of 2.1.0 below still apply - in particular
  `log_level: warn` must be changed to `warning`.

### Security

- **frps is authenticated (H4).** The server-provided `server_ca_pem` is
  accepted only if it consists of 1-8 PEM `CERTIFICATE` blocks, each exactly
  one DER-encoded X.509 **v3** certificate (no trailing bytes; OpenSSL's
  re-encoding must be byte-identical) with the basicConstraints extension
  `cA: TRUE` - private keys, leaf certificates, v1 roots, certificates
  without basicConstraints and junk are rejected. It is re-encoded, persisted
  in the state and written to `/data/frps-ca.pem` (atomic, `root:frpc` 0640).
  `frpc.toml` pins it with `transport.tls.trustedCaFile` and
  `transport.tls.serverName` (`server_name`, else `server_addr`). A response
  without a CA, with an invalid one, or with one that is expired / not yet
  valid while the pinned one is current never replaces or removes a pinned
  CA (no silent downgrade); the panel warns instead. Without any CA (older
  servers) or with `verify_server: false` the panel shows a permanent warning
  and the renderer logs one on every start.
- **Verification fails closed (L-9).** The CA is re-validated on every render.
  A pinned CA that fails (tampered state file, or a CA a laxer validator had
  accepted) falls back to the last valid CA frpc was given
  (`/data/frps-ca.pem`, yellow banner); with no valid CA at all - also when
  the server sent a CA but never a valid one (`server_ca_required`) - the
  renderer removes `frpc.toml`, exits 4 and the frpc service does **not**
  start frpc (red banner). Previously such a CA silently downgraded frpc to an
  unverified connection.
- **"Verified" means frpc logged in with the pinned CA (L-10).** frpc's output
  now passes through a log watcher (`frpclog.py`, unchanged in the add-on log)
  that records login results per configuration fingerprint
  (`/run/frp-mgr/frpc-status.json`). The panel shows *certificate verified*
  only after `login to server success` with exactly the current `frpc.toml` +
  CA; until then *waiting for frpc to log in*, and a red banner when logins
  with the pinned CA fail. Expired / not-yet-valid CAs are flagged (red when
  no certificate of the bundle is currently valid).
- **No Go-template injection into frpc (M-2).** frpc renders its whole
  configuration file as a Go `text/template` with the process environment as
  `.Envs`, and frpc inherited the add-on environment incl. `SUPERVISOR_TOKEN`:
  a tunnel token such as `{{ .Envs.SUPERVISOR_TOKEN }}` from a malicious or
  compromised backend (or `app_base` override) would have been expanded and
  sent to frps. The tunnel token is now restricted to `[A-Za-z0-9._~-]{8,256}`
  (the device token, only ever an HTTP bearer, keeps its header-safe rule);
  every string written into `frpc.toml` (server address, server name, token,
  subdomain, domain, local host, CA path, log level) is checked once more for
  `{{`, `}}` and backticks before rendering, and so is the whole file.
- **frpc runs with a scrubbed environment.** The frpc service starts it with
  `env -i PATH=/usr/bin:/bin HOME=/data [TZ]`, so frpc never sees
  `SUPERVISOR_TOKEN` or any other add-on variable (verified by the E2E
  harness via `/proc/<pid>/environ`).
- **Ingress allow-list without loopback (L-8).** `ALLOWED_INGRESS_IPS`
  defaults to `172.30.32.2` only: the unprivileged frpc user (or any other
  process in the container) can no longer drive the panel through
  `127.0.0.1:8099`. Loopback is accepted only when configured explicitly
  (E2E harness, smoke test - never under Supervisor).
- **Backend responses are size-limited (L-11).** The panel reads at most
  256 KiB of a device-API response; a larger one is rejected (error bodies are
  cut).
- **Ingress allow-list bypass fixed (M3).** The `/_health` exemption, which
  compared Starlette's `request.url.path` (rebuilt from the `Host` header,
  GHSA-86qp-5c8j-p5mr), is gone; a pure ASGI guard in front of every route
  (static files and 404s included) decides from the TCP peer only, and uvicorn
  runs with `--no-proxy-headers`. Regression tests send crafted `Host`
  headers.
- **Python dependencies without known vulnerabilities.** The panel now runs on
  plain Starlette 1.7.0 (FastAPI and pydantic removed) with python-multipart
  0.0.32, uvicorn 0.54.0 and Jinja2 3.1.6, installed from a hash-pinned
  `requirements.txt` (`pip --require-hashes --only-binary=:all:`) into a
  virtualenv instead of Alpine's py3 packages (Starlette 0.47.2: 5 advisories,
  python-multipart 0.0.20: 7 advisories, incl. the Range-header DoS).
- **CSRF protection for the panel.** Every POST must carry
  `Sec-Fetch-Site: same-origin` or a matching `Origin`.
- **Pairing codes stay out of URLs and logs (M4).** The code is no longer put
  into the redirect URL (`?ok=Pairing code ready: ...`, which also ended up in
  uvicorn's access log) nor into the add-on log; it is shown in the page body
  only, with an anti-phishing hint. The status card shows the masked e-mail of
  the paired account ("Paired with g\*\*\*@linumiq.com", from the server's
  `account_email_masked`), so a device paired with a foreign account is
  noticed.
- **AppArmor least privilege.** No `file,` catch-all, no `sys_admin`,
  `sys_ptrace`, `dac_override`, `dac_read_search` or `fsetid`; explicit rules
  for s6-overlay, bashio, the Python virtualenv, frpc and `/data`; signals and
  ptrace reads only within the add-on. Verified under enforcement (full E2E
  run and a CI smoke test with zero denials).
- **frpc runs unprivileged** (`s6-setuidgid frpc`); it cannot read the state
  file with the device token.
- `X-Ingress-Path` is validated before it is used in a redirect (no
  scheme-relative or dot-segment paths).
- File permissions of everything copied into the image are normalised (they
  depended on the build checkout's umask).

### Added

- Advanced option `verify_server` (bool, default on).
- **Automatic tunnel refresh (L-6).** A background thread of the panel
  re-fetches `GET /api/device/tunnel` exactly like **Refresh tunnel config**:
  at start-up, every 12-24 h (random jitter; retried after 1 h when the
  backend is unreachable) and after 3 consecutive frpc login failures with
  the current configuration (TLS verification or authentication - e.g. a CA
  or token rotated server-side; network errors do not count; at most every
  10 min, backing off to 6 h). This also keeps the device's `last_used_at`
  fresh against the server's 180-day inactivity expiry.
- Panel: TLS state of the tunnel server (verified for `<server_name>` after
  frpc's login, CA subject and expiry, or a warning/error), the paired
  account, warnings when the server stops sending its CA, sends an invalid
  one, or the pinned CA expired, and the last automatic refresh.
- `GET /api/status`: `tls_mode` (`verified`, `unverified`, `disabled`,
  `blocked`), `tls_verified`, `tls_login`, `frpc_logged_in_at`, `server_name`,
  `server_ca`, `tls_errors`, `tls_warnings`, `auto_refresh`,
  `account_email_masked`.
- E2E harness: `E2E_FRPS_CA_FILE` (asserts the pinned CA, `trustedCaFile` /
  `serverName`, a verified login and - `E2E_TLS_NEGATIVE` - that frpc refuses
  a certificate for the wrong name), `E2E_FRPS_SERVER_NAME`,
  `E2E_ACCOUNT_EMAIL_MASKED`, `E2E_CREATE_ARGS` (e.g. an AppArmor profile),
  and checks for CSRF, the crafted-`Host` bypass, pairing-code hygiene and the
  unprivileged frpc; frpc's environment (a dummy `SUPERVISOR_TOKEN` must not
  reach it), the default allow-list (a second container: user `frpc` gets 403
  on `127.0.0.1:8099`), `tls_verified` only after the verified login, the
  red `tls_login=failed` state with a wrong `serverName`, and fail-closed
  (no valid CA: frpc not started, `tls_mode=blocked`).
- `tests/apparmor-smoke.sh`: boots the image confined by `apparmor.txt` and
  fails on any denial (run in CI); also checks the frpc log watcher.

### Changed

- The panel's Python dependencies come from `requirements.txt` (hashes) in a
  virtualenv at `/usr/lib/frp-mgr/.venv`; Python writes no bytecode at runtime.
- Unit tests: `FRP_TESTS_REQUIRE_PANEL=1` replaces `FRP_TESTS_REQUIRE_FASTAPI`
  (still accepted).
- AppArmor: processes may read `/proc/<pid>/environ` of their own uid (the
  E2E harness checks frpc's scrubbed environment through it; nothing new is
  exposed).
- Repository: Dependabot also updates the panel's pip requirements
  (`requirements.in` -> hashed `requirements.txt`) and the Dockerfiles' base
  images; the Builder workflow also rebuilds on `.dockerignore` changes and
  rebuilds every add-on when the workflow itself changes.

## [2.1.0] - 2026-10-12

### Breaking - what a 2.0.x user must adjust

The option schema is stricter. Nothing changes for installations that only
set `log_level` to something other than `warn` and leave the advanced options
empty; no re-pairing is needed in any case. Otherwise:

- `log_level: warn` - select `warning`. Supervisor refuses `warn` (and in
  2.0.x it already broke the start).
- `server_addr`, `local_host` (if set) - only letters, digits, `.`, `-` and
  `:` are accepted by Supervisor: replace values containing an underscore
  (e.g. Docker names like `my_service`), a space, `/`, `%` or a scheme
  (`https://...`) by a DNS name without `_` or the IP address. Values that
  pass the schema but are not a host name / IP literal (a `:port` suffix, a
  trailing dot, `a..b`, a label starting/ending with `-`) are ignored by the
  add-on with a panel banner - remove the port (use `server_port` /
  `local_port`) or fix the name.
- `domain_base` (if set) - Supervisor requires at least two dot-separated
  labels of letters, digits and `-`: no leading `*.` or `.`, no trailing `.`,
  no `_`. An IP address, an all-numeric last label or a label starting/ending
  with `-` is ignored by the add-on (banner).
- `app_base`, `api_base` (if set) - URLs with user info (`user:pw@`), a
  query, a fragment or characters outside RFC 3986 are ignored by the add-on
  (banner); an invalid `app_base` blocks pairing, refresh and subdomain
  changes until it is fixed (no silent fallback to production).

`server_port`, `local_port` and empty options are unaffected. See DOCS.md,
"Upgrading from 2.0.x".

### Security

- The pairing panel validates the complete `POST /api/device/code` response
  before storing or rendering it (previously a malicious or compromised
  backend - or anyone able to tamper with a plain-http `app_base` - could
  inject script into the Home Assistant ingress page through the
  verification link or the polling interval): `user_code` `XXXX-XXXX`,
  URL-safe `device_code`, integer `interval` 1-60 s and `expires_in`
  1-3600 s, and verification links that are https (http only for an http
  `app_base`) on exactly `app_base`'s host. Anything else rejects the pairing
  with a clear error. A stored pairing from an older version is re-validated
  before it is shown. Templates keep autoescaping on; the interval reaches
  JavaScript only via `|int|tojson`.
- HTTP redirects are no longer followed (urllib would have replayed the
  device token's `Authorization` header to the redirect target); a 3xx is
  reported as an error. A malformed device token is refused instead of sent.
- Backend error texts and other untrusted strings are sanitised before they
  reach a log line or a banner (CR/LF, control and bidi characters removed,
  length-limited) and known secrets are redacted - an invalid header value
  could previously echo the device token into the log and the panel.
- Host validation rejects IPv6 zone IDs (`fe80::1%...`, Python accepts any
  text after `%`); base URLs with user info are rejected.
- frpc is started only from a valid pairing: the frpc service runs frpc only
  when the renderer exits 0, deletes a leftover `frpc.toml` when the state is
  missing, corrupt or incomplete, and shares a lock with the panel. Unpair
  removes the state first, stops frpc and waits, then removes `frpc.toml`,
  and reports a failed server-side revocation instead of claiming success.
- The `frpc` release tarball is verified against a SHA-256 pinned per
  architecture in the Dockerfile (build fails on mismatch).

### Added

- **Server-provided tunnel settings** (dashboard contract v2.1): the
  `server_addr`, `server_port` and new `domain_base` values returned by
  `GET`/`POST /api/device/tunnel` are validated and persisted in
  `/data/frp-state.json` and used for `frpc.toml`. Precedence per setting:
  add-on option (only when explicitly set) > server-provided value > built-in
  default. Servers that do not return `domain_base` keep working
  (`domain_base` then falls back to `server_addr`, as before).
- **Refresh tunnel config** action in the panel: re-fetches subdomain, token
  and server settings from the account and restarts frpc only if something
  changed. The panel also performs this refresh once in the background on
  every add-on start (best effort), so a token rotated from the dashboard or a
  moved frps endpoint is picked up automatically.
- `GET /api/status` (ingress only): machine-readable panel state without any
  secrets (used by the E2E harness).
- "Choose a subdomain" card when the device is approved but the account has no
  tunnel yet (previously a dead end).
- End-to-end harness `tests/e2e/run.sh` that runs the add-on image outside
  Supervisor against a real (or dev) LinumIQ stack, plus unit tests under
  `tests/unit/`. CI runs them on the host and - including the FastAPI panel
  flows - inside the freshly built amd64 image; shellcheck now also covers the
  s6 `run`/`finish` scripts.
- "Invalid add-on configuration" banner (and `option_errors` in
  `GET /api/status`): options that fail the add-on's own validation are no
  longer ignored silently.

### Changed

- `frpc.toml` is now re-rendered from the persisted state on **every frpc
  (re)start** by `/usr/lib/frp-mgr/config.py` instead of being written only
  once at pairing time; manual edits are overwritten. The frp tunnel token is
  now stored in the state file (chmod 600) - existing 2.0.x installs are
  migrated automatically from their `frpc.toml`, no re-pairing needed.
- The frpc <-> frps connection explicitly sets `transport.tls.enable = true`
  (frpc >= 0.50 already defaulted to TLS; frps accepts TLS clients by default).
- frpc's log level now follows the `log_level` option (was always `info`).
- Add-on options are read from `/data/options.json` instead of through
  `bashio::config`, which needs the Supervisor API; the image now also runs
  outside Supervisor (E2E tests).
- The device token is persisted as soon as it is issued, so a failing tunnel
  fetch right after approval can be recovered with **Refresh** instead of
  requiring a new pairing.
- Backend errors (e.g. `'<name>' is reserved`) are shown verbatim; the local
  reserved-subdomain pre-check matches the server's built-in list.
- Stricter option schema for `log_level`, `server_addr`, `domain_base` and
  `local_host` (see "Breaking" above); every option and server value is
  validated again before it is written to `frpc.toml`.
- "frpc status" only reports `running` when the frpc process itself is up,
  and it is reported in every state (it used to say `stopped` whenever the
  device was not paired, even if frpc was running).

### Fixed

- `log_level: warn` (offered by the 2.0.x schema) made the add-on fail to
  start, because the base image only knows `warning`. The option now offers
  the base image's levels (`trace`, `debug`, `info`, `notice`, `warning`,
  `error`, `fatal`); if you had picked `warn`, select `warning`.
- A pairing poll no longer stops on a transient network error.
- After unpairing (or with a `frpc.toml` left over without a valid state
  file) frpc could keep or start running with the old token while the panel
  showed "stopped".

## [2.0.1] - 2026-06-01

### Added

- `domain_base` advanced override: the public tunnel hostname suffix
  (`subdomain.<domain_base>`) can now be set independently of the frps
  control address (`server_addr`). Defaults to `server_addr`, so production
  behaviour is unchanged; useful for dev stacks where the public domain
  (e.g. `dev.linumiq.net`) differs from the frps control host.

## [2.0.0] - 2026-06-01

### Added

- **Browser-based device pairing** via OAuth2 Device Authorization Grant.
  No more manual token/subdomain configuration — open the ingress panel,
  click "Start Pairing", approve the device in your browser, and the
  tunnel auto-configures.
- **Ingress management panel** (FastAPI + Jinja2) served on the
  Supervisor ingress port. Shows connection status, public URL, frpc
  health, and provides controls to change subdomain or unpair.
- New `frp-mgr` s6 service running the FastAPI panel alongside frpc.
- Auto-polling JavaScript in the pairing UI polls the token endpoint
  until the user approves, then writes `/data/frpc.toml` and starts frpc
  automatically.
- Advanced override options for development/E2E testing:
  `app_base`, `api_base`, `server_addr`, `server_port`, `local_host`,
  `local_port`.

### Changed

- **BREAKING**: Removed user-facing `token`, `subdomain`, `server_addr`,
  `server_port`, `local_host`, `local_port` options. Tunnel configuration
  is now driven entirely by the device-authorization flow via the ingress
  panel.
- `frpc/run` now waits for `/data/frpc.toml` to exist before starting
  (no more blocking on missing config).
- `frpc/finish` no longer brings down the whole add-on container; it
  restarts frpc after a short delay.
- Python dependencies added: `py3-fastapi`, `py3-jinja2`,
  `py3-python-multipart`, `uvicorn` (Alpine packages, no pip).
- AppArmor profile extended to allow Python execution.

## [1.0.0] - 2026-05-21

### Added

- Initial release. Wraps upstream `frpc` v0.65.0 in a Home Assistant
  add-on. Renders `/data/frpc.toml` from the add-on options
  (`server_addr`, `server_port`, `token`, `subdomain`, `local_host`,
  `local_port`, `log_level`) and runs a single long-lived `frpc`
  process under s6-overlay v3. Designed to register with the LinumIQ
  tunneling service (frps + auth-webhook), but works with any frps
  instance that accepts the token format produced by the dashboard.
