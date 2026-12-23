# SIMETBox minimal — Orange Pi Zero 3 (arm64, Ubuntu Jammy)
# Sem unattended-upgrades, sem apt-get update no startup, sem rsyslog/cron.
# O watchdog (Python) só roda medições quando o host está ocioso.
FROM ubuntu:jammy

ENV DEBIAN_FRONTEND=noninteractive \
    SIMET_LOAD_MAX=1.0 \
    SIMET_CYCLE_MINUTES=30 \
    SIMET_CHECK_SECONDS=60

# Dependências de runtime mínimas + repo NIC.br (jammy/arm64)
COPY debian/etc.apt/nicbr-simet.apt.key.gpg /etc/apt/nicbr-simet.apt.key.gpg
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl procps sudo lsb-release python3-minimal \
    && echo "deb [ signed-by=/etc/apt/nicbr-simet.apt.key.gpg pdiffs=no ] http://download.simet.nic.br/medidores/simet-ma/linux/apt/ubuntu jammy main" \
         > /etc/apt/sources.list.d/nicbr-simet.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends simet-ma simet-lmapd \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

COPY docker-minimal/entrypoint.sh /usr/local/bin/simet-entrypoint.sh
COPY docker-minimal/watchdog.py   /usr/local/bin/simet-watchdog.py
RUN chmod +x /usr/local/bin/simet-entrypoint.sh /usr/local/bin/simet-watchdog.py

VOLUME ["/opt/simet/etc/simet", "/data"]

ENTRYPOINT ["/usr/local/bin/simet-entrypoint.sh"]
