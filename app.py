from flask import Flask, request, jsonify

app = Flask(__name__)

# Armazenamento em memória para simular o estado do pipeline
eventos_processados = {}  # event_id -> dados
dlq = []                  # Dead Letter Queue para eventos inválidos
logs_pipeline = []

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "projeto_id": "4494"}), 200

@app.route("/eventos", methods=["POST"])
def receber_evento():
    dados = request.get_json(silent=True)
    
    # Validação de entrada (devolve 400 e isola na DLQ)
    if not dados or "event_id" not in dados or "temperatura" not in dados:
        motivo = "Payload inválido: 'event_id' e 'temperatura' são obrigatórios."
        dlq.append({"payload": dados, "erro": motivo})
        msg = f"[4494][DLQ] Evento inválido isolado: {dados}"
        logs_pipeline.append(msg)
        print(msg, flush=True)
        return jsonify({"erro": motivo, "status": "dlq"}), 400

    if not isinstance(dados["temperatura"], (int, float)):
        motivo = "Tipo inválido: 'temperatura' deve ser numérico."
        dlq.append({"payload": dados, "erro": motivo})
        msg = f"[4494][DLQ] Tipo inválido isolado: {dados}"
        logs_pipeline.append(msg)
        print(msg, flush=True)
        return jsonify({"erro": motivo, "status": "dlq"}), 400

    event_id = str(dados["event_id"])

    # Idempotência: ignora se o event_id já foi processado
    if event_id in eventos_processados:
        msg = f"[4494][IDEMPOTENCIA] Evento duplicado ignorado: {event_id}"
        logs_pipeline.append(msg)
        print(msg, flush=True)
        return jsonify({"status": "duplicado_ignorado", "event_id": event_id}), 200

    # Processamento e ACK após concluir
    alerta = dados["temperatura"] > 30.0
    registro = {
        "event_id": event_id,
        "sensor": dados.get("sensor", "sensor-padrao-4494"),
        "temperatura": dados["temperatura"],
        "alerta_ia": alerta
    }
    eventos_processados[event_id] = registro
    msg = f"[4494][ACK] Evento processado com sucesso: {event_id}"
    logs_pipeline.append(msg)
    print(msg, flush=True)

    return jsonify({"status": "processado_ack", "dados": registro}), 201

@app.route("/resumo", methods=["GET"])
def resumo():
    total = len(eventos_processados)
    temps = [e["temperatura"] for e in eventos_processados.values()]
    media = round(sum(temps) / total, 2) if total > 0 else 0.0
    alertas = sum(1 for e in eventos_processados.values() if e["alerta_ia"])

    return jsonify({
        "identificador_matricula": "4494",
        "total_eventos_validos": total,
        "media_temperatura": media,
        "total_alertas_ia": alertas,
        "total_dlq": len(dlq),
        "eventos": list(eventos_processados.values()),
        "dlq_detalhes": dlq
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
