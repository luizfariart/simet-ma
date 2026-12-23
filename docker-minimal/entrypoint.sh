#!/bin/bash
# Entrypoint do SIMETBox minimal (Orange Pi).
# Registra o agente uma única vez (identidade persistida no volume)
# e depois entrega o controle ao watchdog, que só mede quando o host
# está ocioso. Sem apt-get update, sem unattended-upgrades, sem rsyslog.
set -e

SUSER=nicbr-simet
AGENT_ID_FILE=/opt/simet/etc/simet/agent-id-v2
REGISTER=/opt/simet/bin/simet_register_ma.sh

mkdir -p /data/ciclos

if [ ! -s "$AGENT_ID_FILE" ]; then
    echo "SIMETBox-minimal: registrando agente no SIMET2..."
    sudo -u "$SUSER" -g "$SUSER" -H -n "$REGISTER" -- --boot || {
        echo "SIMETBox-minimal: registro falhou, tentando de novo em 60s" >&2
        sleep 60
        sudo -u "$SUSER" -g "$SUSER" -H -n "$REGISTER" -- --boot
    }
    echo "SIMETBox-minimal: agent-id=$(cat "$AGENT_ID_FILE" 2>/dev/null || echo '?')"
fi

echo "SIMETBox-minimal: iniciando watchdog (mede só quando o Pi está ocioso)"
exec python3 /usr/local/bin/simet-watchdog.py
