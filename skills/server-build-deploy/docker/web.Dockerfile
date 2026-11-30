ARG RUNTIME_BASE
FROM ${RUNTIME_BASE}
ARG SOURCE_COMMIT
LABEL org.opencontainers.image.revision=${SOURCE_COMMIT}
USER root
# Distribution nginx, not a published Jitsi application image. Record exact packages.
RUN apt-dpkg-wrap apt-get update && apt-dpkg-wrap apt-get install -y --no-install-recommends nginx curl dnsutils jq socat \
    && mkdir -p /etc/nginx/modules-enabled /storage /usr/share/jitsi-meet \
    && chown s6:s6 /storage && rm -f /etc/nginx/conf.d/default.conf \
    && rm -rf /var/lib/nginx && ln -s /run/web/tmp /var/lib/nginx && apt-cleanup
COPY rootfs/ /
COPY payload/ /usr/share/jitsi-meet/
# Static bundles (app.bundle.min.js ~3.6MB) dominate join time on slow links.
# Stock nginx gzip only covers text/html; extend to the heavy static types.
RUN printf '%s\n' \
    'gzip_vary on;' \
    'gzip_proxied any;' \
    'gzip_comp_level 5;' \
    'gzip_min_length 1024;' \
    'gzip_types text/css text/plain application/javascript text/javascript application/json image/svg+xml application/wasm;' \
    > /etc/nginx/conf.d/gzip-static.conf
RUN mv /usr/share/jitsi-meet/interface_config.js /defaults/interface_config.js \
    && ln -s /run/web/.well-known /usr/share/jitsi-meet/.well-known \
    && chmod 0755 /etc/s6-overlay/scripts/* && test -s /usr/share/jitsi-meet/libs/app.bundle.min.js
ENV DISABLE_HTTPS=1 ENABLE_LETSENCRYPT=0
EXPOSE 8000 8443
VOLUME ["/config", "/usr/share/jitsi-meet/transcripts"]
USER s6
