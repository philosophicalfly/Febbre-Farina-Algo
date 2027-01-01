# `server`: the game server. `lab`: the same, with the test players and the tools to spoil a network.
ARG BASE=debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979

FROM ${BASE} AS server
RUN apt-get update && apt-get install -y --no-install-recommends libfontconfig1 ca-certificates && rm -rf /var/lib/apt/lists/* \
 && useradd --uid 10001 --no-create-home febbre && install -d -o febbre /run/ff /srv/tracks /srv/raced
ARG TARGETARCH
COPY --chmod=755 godot.${TARGETARCH} /usr/local/bin/godot
COPY --chmod=755 run-server.sh /usr/local/bin/
COPY app /app
COPY world /app/assets/world/tracks
ENV HOME=/tmp FF_RUN_DIR=/run/ff
USER febbre
HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=3 CMD ["run-server.sh", "healthy"]
CMD ["run-server.sh"]

FROM server AS lab
USER root
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 procps && rm -rf /var/lib/apt/lists/*
ENV GODOT_SILENCE_ROOT_WARNING=1
COPY --chmod=755 lag.sh /usr/local/bin/
COPY tests /app/tests
