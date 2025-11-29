# paralelo/benchmark.py
import time
import numpy as np
from multiprocessing import Pool, cpu_count
from fuzzy.sistema import SistemaDifuso
from paralelo.worker import simular_caso


# ------------------------------------------------------------
# GENERACIÓN DE CASOS -> 100% válidos para activación difusa
# ------------------------------------------------------------
def generar_casos(n):
    """
    Genera n combinaciones válidas y estables para el sistema difuso.
    Para evitar casos sin disparo de reglas, usamos valores
    representativos de cada conjunto de pertenencia.
    """
    # Valores representativos por MF
    horas = [2, 8, 14, 20]        # madrugada, pico, tarde, noche
    climas = [0.0, 1.0, 2.0]      # soleado, nublado, lluvioso
    dias = [0, 1]                 # laboral, fin de semana

    casos = []
    for _ in range(n):
        h = np.random.choice(horas)
        c = np.random.choice(climas)
        d = np.random.choice(dias)
        casos.append((h, c, d))

    return casos


# ------------------------------------------------------------
# EJECUCIÓN SECUENCIAL
# ------------------------------------------------------------
def ejecutar_secuencial(casos):
    s = SistemaDifuso()
    resultados = []
    t0 = time.time()

    for c in casos:
        try:
            r = s.predecir(*c)
            resultados.append((c, r))
        except Exception as e:
            # Guardamos el error para depuración pero sin romper la corrida
            resultados.append((c, f"ERROR: {e}"))

    t1 = time.time()
    return resultados, (t1 - t0)


# ------------------------------------------------------------
# EJECUCIÓN PARALELA
# ------------------------------------------------------------
def ejecutar_paralelo(casos, procesos=None):
    if procesos is None:
        procesos = max(1, cpu_count() - 1)

    t0 = time.time()

    with Pool(processes=procesos) as pool:
        resultados = pool.map(simular_caso, casos)

    t1 = time.time()
    return resultados, (t1 - t0)


# ------------------------------------------------------------
# FUNCIÓN PRINCIPAL DE BENCHMARK
# ------------------------------------------------------------
def benchmark(n_casos=200, procesos=None):
    casos = generar_casos(n_casos)

    sec_res, t_seq = ejecutar_secuencial(casos)
    par_res, t_par = ejecutar_paralelo(casos, procesos=procesos)

    return {
        "n": n_casos,
        "tiempo_secuencial": t_seq,
        "tiempo_paralelo": t_par,
        "speedup": t_seq / t_par if t_par > 0 else None,
        "resultados_secuencial": sec_res,
        "resultados_paralelo": par_res
    }
