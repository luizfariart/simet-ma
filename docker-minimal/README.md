# SIMETBox minimal — Orange Pi Zero 3

Container ultra-leve do SIMET2 (NIC.br) para o Orange Pi Zero 3 (arm64, Ubuntu Jammy).
Só mede quando o Pi está ocioso.

## Como funciona

- `Dockerfile` — base Ubuntu Jammy, só `simet-ma` + `simet-lmapd` do repo NIC.br.
  Sem `unattended-upgrades` e sem `apt update` a cada início (o container de
  referência saturava a CPU e travava o SSH do Pi).
- `entrypoint.sh` — registra o agente uma vez (volume persistido) e executa o watchdog.
- `watchdog.py` — lê a carga de 1 min (`/proc/loadavg`); só mede se
  `SIMET_LOAD_MAX` (padrão 1.0) e passaram `SIMET_CYCLE_MINUTES` (padrão 30).
  Cada ciclo roda TWAMP (latência/jitter/perda) e TCPBW (vazão).
- `relatorio.py` — gera relatório HTML local a partir de `/data/ultimo.json`
  e dos logs de `/data/ciclos/`.
- `docker-compose.yml` — network host, caps `NET_ADMIN`/`NET_RAW`, volumes de
  identidade e de dados.

## Uso

```bash
docker compose -f docker-minimal/docker-compose.yml build
docker compose -f docker-minimal/docker-compose.yml up -d
```

## Agente registrado

- agent-id: `7252a0ec-fed2-11f1-a324-e27abbce18c1`
- vlabel: `N00p-3SUalMGkYXBjMKm9NGYfM`
- Portal: https://pas.nic.br
