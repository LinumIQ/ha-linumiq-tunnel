# LinumIQ Tunnel - Home Assistant app image.
#
# Build arguments (`docker build --build-arg BUILD_ARCH=<arch> .` works):
#   BUILD_FROM     the base image (default below; Supervisor 2026.04.0 and
#                  later and the builder actions no longer pass it, and
#                  there is no build.yaml)
#   BUILD_ARCH     amd64 | aarch64: REQUIRED here (unlike the Caddy mTLS
#                  Proxy app) because it selects the frpc download; passed
#                  by the publish workflow (home-assistant/builder actions)
#                  and by the Supervisor's local build; also used in labels.
#   BUILD_VERSION  the app version: passed by the publish workflow and by
#                  the Supervisor's local build; only used in labels.
# The workflow sets the labels io.hass.* and org.opencontainers.image.* again
# explicitly (its values win), among them org.opencontainers.image.created
# and .revision, which only it knows; the LABEL block at the end keeps a
# local build complete.
ARG BUILD_FROM=ghcr.io/hassio-addons/base:21.0.11

# hadolint ignore=DL3006
FROM ${BUILD_FROM}

# Build arguments of the final stage (see the top).
ARG BUILD_ARCH
ARG BUILD_VERSION

# Pinned upstream frp release (v0.72.x line) and the SHA-256 of each release
# tarball, as published in the release's frp_sha256_checksums.txt. Bumping
# FRP_VERSION requires updating both checksums; the build fails on a mismatch.
ARG FRP_VERSION=0.72.0
ARG FRP_SHA256_AMD64=daf719b32ca2778770bb92955e231a07414d754378b9af328aa2642862479804
ARG FRP_SHA256_ARM64=02180b857480302fd934e9ddbd50fe2f73229f99062f88756abc6de9df5e95cf

# The hassio-addons base already provides bash, jq, curl, tzdata,
# ca-certificates, s6-overlay and bashio. Added here:
#   - frpc (upstream GitHub release, checksum-verified) and the unprivileged
#     `frpc` system user it runs as;
#   - python3 + a virtualenv with the panel's dependencies, installed by pip
#     from requirements.txt with --require-hashes (wheels only, no compiler;
#     pip itself is removed again in the same layer). PIP_EXTRA_INDEX_URL
#     (set by the base image to Home Assistant's wheel index) is unset: only
#     PyPI is consulted, exactly as when requirements.txt was generated.
#   - libcrypto3 + libssl3 (OpenSSL, used by Python's ssl module for the
#     panel's HTTPS calls to the LinumIQ server): the base image installs and
#     pins them (`libcrypto3=<ver>` in its apk world, 3.5.9-r0 in base
#     21.0.11), so `apk add python3` alone kept that version even after
#     Alpine shipped a fixed one (3.5.9-r1). `apk add --upgrade` with their
#     names replaces the pin and upgrades them to the repository's current
#     OpenSSL on every build (a plain `apk add` of an installed package keeps
#     its version unless a new dependency needs a newer one: that is what
#     upgrades them in the Caddy mTLS Proxy app, whose `openssl` needs the
#     exact same version). The build prints the installed versions.
# hadolint ignore=DL3003
RUN set -eux; \
    case "${BUILD_ARCH}" in \
        amd64)   FRP_ARCH=linux_amd64; FRP_SHA256="${FRP_SHA256_AMD64}" ;; \
        aarch64) FRP_ARCH=linux_arm64; FRP_SHA256="${FRP_SHA256_ARM64}" ;; \
        *) echo "Unsupported BUILD_ARCH: ${BUILD_ARCH}" >&2; exit 1 ;; \
    esac; \
    cd /tmp; \
    curl -fsSLo frp.tar.gz \
        "https://github.com/fatedier/frp/releases/download/v${FRP_VERSION}/frp_${FRP_VERSION}_${FRP_ARCH}.tar.gz"; \
    printf '%s  frp.tar.gz\n' "${FRP_SHA256}" > frp.tar.gz.sha256; \
    sha256sum -c frp.tar.gz.sha256; \
    tar -xzf frp.tar.gz; \
    install -m 0755 "frp_${FRP_VERSION}_${FRP_ARCH}/frpc" /usr/bin/frpc; \
    rm -rf frp.tar.gz frp.tar.gz.sha256 "frp_${FRP_VERSION}_${FRP_ARCH}"; \
    /usr/bin/frpc --version; \
    addgroup -S frpc; \
    adduser -S -D -H -h /nonexistent -s /sbin/nologin -G frpc frpc

COPY requirements.txt /tmp/frp-mgr-requirements.txt

# hadolint ignore=DL3018
RUN set -eux; \
    unset PIP_EXTRA_INDEX_URL; \
    apk add --no-cache --upgrade libcrypto3 libssl3; \
    apk add --no-cache python3; \
    apk info -e -v libcrypto3 libssl3; \
    python3 -m venv /usr/lib/frp-mgr/.venv; \
    /usr/lib/frp-mgr/.venv/bin/pip install --no-cache-dir --disable-pip-version-check \
        --require-hashes --only-binary=:all: -r /tmp/frp-mgr-requirements.txt; \
    /usr/lib/frp-mgr/.venv/bin/pip uninstall --yes --disable-pip-version-check pip; \
    rm -f /tmp/frp-mgr-requirements.txt; \
    /usr/lib/frp-mgr/.venv/bin/python3 -c 'import jinja2, python_multipart, starlette, uvicorn; print("starlette", starlette.__version__)'

# The panel and the renderer run with the virtualenv's interpreter. Python
# never writes bytecode at runtime (the code is precompiled below; the
# AppArmor profile does not allow writes under /usr).
ENV PATH="/usr/lib/frp-mgr/.venv/bin:${PATH}" \
    PYTHONDONTWRITEBYTECODE=1

# Copy the s6-overlay services and the frp-mgr panel / renderer. The
# services are defined in /etc/s6-overlay/s6-rc.d and started through the
# `user` bundle in /etc/s6-overlay/user-bundles.d (s6-overlay >= 3.2.3.2,
# base image 21.x): a bundle left in s6-rc.d/user makes s6-overlay's
# rc.init rewrite it at every start, which the AppArmor profile denies.
# The oneshot frp-init makes the container environment directory (holds the
# Supervisor API token) root-only; both longruns depend on it and on the
# base image's `base` bundle.
COPY rootfs /

# Normalise the permissions of everything copied from rootfs/ (the build
# context's modes depend on the checkout's umask; frpc runs unprivileged and
# must be able to traverse /etc), make every executable asset executable in
# one place, precompile the panel and pre-create the runtime data directory
# (bind-mounted by Supervisor; used as-is outside it). The build fails on a
# base image whose s6-overlay does not start bundles from user-bundles.d
# (base < 21: none of the app's services would start), and when the
# frp-init oneshot is missing from the bundle or from either longrun's
# dependencies (frpc could read the Supervisor API token).
RUN if [ -e /etc/s6-overlay/s6-rc.d/user ] \
        || [ ! -f /etc/s6-overlay/user-bundles.d/user/type ]; then \
        echo "BUILD_FROM: s6-overlay without user-bundles.d (need base 21.x)" >&2; \
        exit 1; \
    fi \
    && for f in \
        /etc/s6-overlay/s6-rc.d/frp-init/type \
        /etc/s6-overlay/s6-rc.d/frp-init/up \
        /etc/s6-overlay/s6-rc.d/frp-init/run \
        /etc/s6-overlay/user-bundles.d/user/contents.d/frp-init \
        /etc/s6-overlay/s6-rc.d/frpc/dependencies.d/frp-init \
        /etc/s6-overlay/s6-rc.d/frp-mgr/dependencies.d/frp-init; do \
        test -f "${f}" || { echo "rootfs: ${f} missing (frp-init oneshot)" >&2; exit 1; }; \
    done \
    && find /etc/s6-overlay/s6-rc.d /etc/s6-overlay/user-bundles.d /usr/lib/frp-mgr \
        -path /usr/lib/frp-mgr/.venv -prune \
        -o -type d -exec chmod 0755 {} + -o -type f -exec chmod 0644 {} + \
    && chmod 0755 /etc /etc/s6-overlay /usr /usr/lib \
    && chmod a+x \
        /etc/s6-overlay/s6-rc.d/frp-init/run \
        /etc/s6-overlay/s6-rc.d/frpc/run \
        /etc/s6-overlay/s6-rc.d/frpc/finish \
        /etc/s6-overlay/s6-rc.d/frp-mgr/run \
        /etc/s6-overlay/s6-rc.d/frp-mgr/finish \
    && /usr/lib/frp-mgr/.venv/bin/python3 -m compileall -q \
        /usr/lib/frp-mgr/app.py /usr/lib/frp-mgr/config.py /usr/lib/frp-mgr/frpclog.py \
        /usr/lib/frp-mgr/integration_api.py \
    && mkdir -p /data

# Image labels (the Supervisor reads only io.hass.arch and io.hass.version;
# the rest is description; io.hass.type "app" is what the Supervisor's own
# local builds set since 2026.04). Name, description and URL are config.yaml's
# `name`, `description` (folded to one line) and `url`, exactly as the publish
# workflow sets them (tests/unit/test_config.py checks it), so every build
# carries the same labels except org.opencontainers.image.created and
# .revision, which only the publish workflow adds.
LABEL \
    io.hass.name="LinumIQ Tunnel" \
    io.hass.description="Makes Home Assistant reachable at https://<subdomain>.linumiq.net over a persistent, outbound-only reverse tunnel. Pair the app with your LinumIQ account using a simple browser-based device-authorization flow - no manual tokens or config files required. Manage the subdomain directly from the app's panel." \
    io.hass.type="app" \
    io.hass.url="https://github.com/LinumIQ/ha-linumiq-tunnel" \
    io.hass.arch="${BUILD_ARCH}" \
    io.hass.version="${BUILD_VERSION}" \
    maintainer="LinumIQ <opensource@linumiq.com>" \
    org.opencontainers.image.title="LinumIQ Tunnel" \
    org.opencontainers.image.description="Makes Home Assistant reachable at https://<subdomain>.linumiq.net over a persistent, outbound-only reverse tunnel. Pair the app with your LinumIQ account using a simple browser-based device-authorization flow - no manual tokens or config files required. Manage the subdomain directly from the app's panel." \
    org.opencontainers.image.vendor="LinumIQ" \
    org.opencontainers.image.authors="LinumIQ <opensource@linumiq.com>" \
    org.opencontainers.image.licenses="Apache-2.0" \
    org.opencontainers.image.url="https://github.com/LinumIQ/ha-linumiq-tunnel" \
    org.opencontainers.image.source="https://github.com/LinumIQ/ha-linumiq-tunnel" \
    org.opencontainers.image.documentation="https://github.com/LinumIQ/ha-linumiq-tunnel/blob/main/linumiq-tunnel/DOCS.md" \
    org.opencontainers.image.version="${BUILD_VERSION}"
