# app.py
from flask import Flask, render_template, request, jsonify
from fuzzy.sistema import SistemaDifuso
from paralelo.benchmark import benchmark as run_benchmark
import time

app = Flask(__name__, static_folder="static", template_folder="templates")

# Creamos una única instancia del sistema (construye mfs y reglas)
# NOTA: SistemaDifuso.predecir crea simulador nuevo por llamada (según tu versión corregida).
sistema = SistemaDifuso()

# Mapa: coordenadas placeholder de Avenida Cero (línea). Reemplaza con coords reales si las tienes.
# Formato: list of [lat, lon]
AVENIDA_CERO_POLYLINE = [
    [7.89474, -72.50490],
    [7.89369, -72.50488],
    [7.89263, -72.50486],
    [7.89158, -72.50484],
    [7.89053, -72.50482],
    [7.88949, -72.50480],
    [7.88844, -72.50478],
    [7.88739, -72.50476],
    [7.88634, -72.50474],
]



@app.route("/")
def index():
    # Mandamos universos y MFs para dibujar gráficas (Chart.js)
    universos = sistema.universos
    mfs = sistema.mfs
    # Serializar arrays a listas para JS
    payload = {
        "universos": {k: v.tolist() for k, v in universos.items()},
        "mfs": {var: {name: arr.tolist() for name, arr in mfs[var].items()} for var in mfs},
        "avenida_cero": AVENIDA_CERO_POLYLINE
    }
    return render_template("index.html", payload=payload)


@app.route("/predict", methods=["POST"])
def predict():
    data = request.json
    hora = float(data.get("hora", 8))
    clima = float(data.get("clima", 0.0))
    dia = float(data.get("dia", 0))

    try:
        valor, etiqueta = sistema.predecir(hora, clima, dia)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    # color según valor (0-10)
    if valor < 4.0:
        color = "#2ECC71"  # verde
    elif valor < 7.0:
        color = "#F1C40F"  # amarillo
    else:
        color = "#E74C3C"  # rojo

    return jsonify({
        "valor": round(valor, 2),
        "etiqueta": etiqueta,
        "color": color
    })


@app.route("/benchmark", methods=["POST"])
def benchmark():
    # Opcional: recibir n_casos y procesos
    body = request.json or {}
    n = int(body.get("n", 200))
    procesos = body.get("procesos", None)
    t0 = time.time()
    result = run_benchmark(n_casos=n, procesos=procesos)
    t1 = time.time()
    result["elapsed_total"] = t1 - t0
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
