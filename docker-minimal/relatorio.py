#!/usr/bin/env python3
"""Gera um relatório HTML local a partir dos ciclos do SIMETBox minimal.

Uso: python3 relatorio.py [diretório de dados] [arquivo de saída]
Padrão: lê /data (ou ./dados) e grava relatorio.html ao lado.
"""
import glob
import html
import json
import os
import sys
from datetime import datetime

DATA_DIR = sys.argv[1] if len(sys.argv) > 1 else "/data"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(DATA_DIR, "relatorio.html")


def load_summary():
    path = os.path.join(DATA_DIR, "ultimo.json")
    if os.path.exists(path):
        try:
            with open(path) as f:
                return json.load(f)
        except Exception:
            pass
    return None


def list_cycles():
    files = sorted(glob.glob(os.path.join(DATA_DIR, "ciclos", "*.log")))
    rows = []
    for path in files[-30:]:  # últimos 30 ciclos
        name = os.path.basename(path)
        stamp, test = name[:-4].rsplit("-", 1) if "-" in name else (name, "?")
        try:
            size = os.path.getsize(path)
        except OSError:
            size = 0
        rows.append((stamp, test, size))
    return rows


def main():
    summary = load_summary()
    cycles = list_cycles()
    rows_html = "".join(
        f"<tr><td>{html.escape(stamp)}</td><td>{html.escape(test)}</td>"
        f"<td>{size} bytes</td></tr>"
        for stamp, test, size in reversed(cycles)
    ) or '<tr><td colspan="3">Nenhum ciclo ainda.</td></tr>'

    if summary:
        status = (
            f"<p><b>Último ciclo:</b> {html.escape(str(summary.get('timestamp', '?')))} "
            f"— TWAMP {'OK' if summary.get('twamp_ok') else 'falhou'}, "
            f"TCPBW {'OK' if summary.get('tcpbw_ok') else 'falhou'} "
            f"(carga do host: {summary.get('host_load1')})</p>"
        )
    else:
        status = "<p>Nenhum ciclo registrado ainda.</p>"

    page = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>SIMETBox minimal — Orange Pi</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem}}
table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ccc;padding:.4rem .6rem;text-align:left}}
th{{background:#eef}}
</style></head><body>
<h1>SIMETBox minimal — Orange Pi</h1>
<p>Medições oficiais NIC.br (SIMET2), feitas localmente no Orange Pi
pela eth0, apenas quando o host está ocioso. Resultados completos no
portal <a href="https://pas.nic.br">pas.nic.br</a>.</p>
{status}
<h2>Ciclos recentes</h2>
<table><tr><th>Horário (UTC)</th><th>Teste</th><th>Log</th></tr>
{rows_html}</table>
<p><small>Gerado em {datetime.now().isoformat(timespec='seconds')}</small></p>
</body></html>"""
    with open(OUT, "w") as f:
        f.write(page)
    print(f"Relatório gerado: {OUT}")


if __name__ == "__main__":
    main()
