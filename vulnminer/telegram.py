"""Notificación sin ejecución de código del repositorio analizado."""
import json
import os
import sys
import time
from urllib import request, error

def notify(report_path):
    report = json.loads(open(report_path, encoding="utf-8").read())
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        raise ValueError("Faltan secretos de Telegram")
    findings = report.get("hallazgos", [])
    cats = sorted({c for f in findings for c in f.get("owasp_top10_2025", []) + f.get("owasp_api_2023", [])})
    message = (f"VulnMiner: {report.get('resultado')}\nRepositorio: {report.get('proyecto')}\n"
               f"Commit: {report.get('commit_analizado')}\nPR: {report.get('pull_request')}\n"
               f"Ramas: {report.get('rama_origen')} → {report.get('rama_destino')}\n"
               f"Hallazgos: {len(findings)}\nCategorías: {', '.join(cats)}\n"
               f"Servicios: {', '.join(sorted({f.get('servicio', '') for f in findings}))}\n"
               f"Ejecución: {os.getenv('GITHUB_SERVER_URL', '')}/{os.getenv('GITHUB_REPOSITORY', '')}/actions/runs/{report.get('ejecucion')}")[:3900]
    payload = json.dumps({"chat_id": chat, "text": message}).encode()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    for attempt in range(3):
        try:
            with request.urlopen(request.Request(url, data=payload, headers={"Content-Type": "application/json"}), timeout=8) as response:
                if json.load(response).get("ok"):
                    return True
        except (error.URLError, TimeoutError, ValueError):
            if attempt < 2:
                time.sleep(2 ** attempt)
    print("Error de notificación Telegram", file=sys.stderr)
    return False
