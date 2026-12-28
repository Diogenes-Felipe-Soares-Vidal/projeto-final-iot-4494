import sys
import requests

URL_BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080"

eventos = [
    {"event_id": "4494-evt-01", "sensor": "estufa-A", "temperatura": 24.5},
    {"event_id": "4494-evt-02", "sensor": "estufa-B", "temperatura": 33.8},
    {"event_id": "4494-evt-01", "sensor": "estufa-A", "temperatura": 24.5},  # Duplicado
    {"sensor": "estufa-C"}  # Inválido (sem event_id e temperatura -> vai para DLQ)
]

print(f"=== Iniciando Simulador IoT 4494 -> {URL_BASE} ===")
for ev in eventos:
    r = requests.post(f"{URL_BASE}/eventos", json=ev)
    print(f"Enviado: {ev} | Status: {r.status_code} | Resposta: {r.json()}")

print("\n=== Consultando Resumo Processado ===")
res = requests.get(f"{URL_BASE}/resumo")
print(res.json())
