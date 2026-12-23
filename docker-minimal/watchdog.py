#!/usr/bin/env python3
"""Watchdog do SIMETBox minimal.

Lê a carga do host (/proc/loadavg, visível com --network host) e só
executa um ciclo de medição (TWAMP + TCPBW) quando o Orange Pi está
ocioso. Cada ciclo grava um log em /data/ciclos/ e um resumo JSON
em /data/ultimo.json. Os resultados também sobem para o portal
https://pas.nic.br (agent-id persistido no volume).

Variáveis de ambiente:
  SIMET_LOAD_MAX       carga média (1 min) máxima p/ medir (padrão 1.0)
  SIMET_CYCLE_MINUTES   intervalo mínimo entre ciclos (padrão 30)
  SIMET_CHECK_SECONDS  intervalo de verificação (padrão 60)
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

LOAD_MAX = float(os.environ.get("SIMET_LOAD_MAX", "1.0"))
CYCLE_MINUTES = int(os.environ.get("SIMET_CYCLE_MINUTES", "30"))
CHECK_SECONDS = int(os.environ.get("SIMET_CHECK_SECONDS", "60"))

DATA_DIR = "/data"
CICLOS_DIR = os.path.join(DATA_DIR, "ciclos")
RUN = "/opt/simet/bin/simet-ma_run.sh"
SUSER = "nicbr-simet"


def log(msg):
    print(f"[{datetime.now(timezone.utc).isoformat(timespec='seconds')}] {msg}",
          flush=True)


def host_load1():
    """Carga média de 1 minuto do host (via /proc/loadavg)."""
    try:
        with open("/proc/loadavg") as f:
            return float(f.read().split()[0])
    except Exception:
        return 99.0


def run_test(name, stamp):
    """Executa um teste pontual e salva o log do ciclo."""
    log_path = os.path.join(CICLOS_DIR, f"{stamp}-{name}.log")
    log(f"medindo {name}...")
    try:
        proc = subprocess.run(
            ["sudo", "-u", SUSER, "-g", SUSER, "-H", "-n", RUN, "--test", name],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=600, text=True,
        )
        with open(log_path, "w") as f:
            f.write(proc.stdout or "")
        log(f"{name}: rc={proc.returncode} -> {log_path}")
        return proc.returncode == 0
    except Exception as exc:  # timeout, sudo, etc.
        with open(log_path, "w") as f:
            f.write(f"ERRO: {exc}\n")
        log(f"{name}: ERRO {exc}")
        return False


def main():
    os.makedirs(CICLOS_DIR, exist_ok=True)
    last_cycle = 0.0
    while True:
        load = host_load1()
        now = time.time()
        if load <= LOAD_MAX and now - last_cycle >= CYCLE_MINUTES * 60:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            log(f"host ocioso (load1={load:.2f} <= {LOAD_MAX}) — ciclo de medição")
            ok_twamp = run_test("TWAMP", stamp)
            ok_tcpbw = run_test("TCPBW", stamp)
            summary = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "host_load1": load,
                "twamp_ok": ok_twamp,
                "tcpbw_ok": ok_tcpbw,
                "agent_id": open("/opt/simet/etc/simet/agent-id-v2").read().strip()
                if os.path.exists("/opt/simet/etc/simet/agent-id-v2") else None,
            }
            with open(os.path.join(DATA_DIR, "ultimo.json"), "w") as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            last_cycle = now
        else:
            log(f"aguardando ociosidade (load1={load:.2f}, "
                f"limite={LOAD_MAX}, ciclo em {CYCLE_MINUTES} min)")
        time.sleep(CHECK_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
