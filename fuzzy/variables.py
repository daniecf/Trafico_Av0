# fuzzy/variables.py
import numpy as np

def crear_universos():
    """
    Define los universos para las variables de entrada/salida.
    Devuelve un dict con arrays numpy para cada variable.
    """
    universos = {
        # hora del día: universo en horas 0..23 (puedes usar decimal para minutos)
        "hora": np.linspace(0, 23, 24),
        # clima: codificamos como 0: soleado, 1: nublado, 2: lluvioso,
        # pero para fuzzificar usamos un continuo 0..2 para permitir transiciones
        "clima": np.linspace(0, 2, 201),
        # día: 0..1 (0 laboral, 1 fin de semana) con suavidad
        "dia": np.linspace(0, 1, 101),
        # salida: nivel de tráfico 0..10 (bajo..alto)
        "trafico": np.linspace(0, 10, 201),
    }
    return universos

def funciones_pertenencia(universos):
    """
    Construye funciones de pertenencia triangulares/trapezoidales.
    Devuelve diccionario de funciones (arrays).
    """
    import skfuzzy as fuzz

    u_hora = universos["hora"]
    u_clima = universos["clima"]
    u_dia = universos["dia"]
    u_traf = universos["trafico"]

    # Hora: definimos tres conjuntos: mañana (6-11), pico (7-9 y 16-18),
    # tarde (12-17) y noche (18-23 + 0-5). Para simplicidad: mañana, pico, noche.
    hora_temp = {}
    hora_temp["temprano"] = fuzz.trapmf(u_hora, [0, 0, 5, 7])   # madrugada → temprano
    hora_temp["pico_manana"] = fuzz.trimf(u_hora, [6, 8, 10])
    hora_temp["tarde"] = fuzz.trimf(u_hora, [11, 14, 17])
    hora_temp["noche"] = fuzz.trapmf(u_hora, [17, 19, 23, 23])

    # Clima: 0 (soleado) a 2 (lluvioso)
    clima_temp = {}
    clima_temp["soleado"] = fuzz.trapmf(u_clima, [0.0, 0.0, 0.2, 0.8])
    clima_temp["nublado"] = fuzz.trimf(u_clima, [0.6, 1.0, 1.4])
    clima_temp["lluvioso"] = fuzz.trapmf(u_clima, [1.1, 1.4, 2.0, 2.0])

    # Dia: laboral (0) vs fin de semana (1)
    dia_temp = {}
    dia_temp["laboral"] = fuzz.trapmf(u_dia, [0.0, 0.0, 0.2, 0.5])
    dia_temp["fin_semana"] = fuzz.trapmf(u_dia, [0.5, 0.8, 1.0, 1.0])

    # Trafico: bajo(0..3), medio(3..7), alto(7..10)
    traf_temp = {}
    traf_temp["bajo"] = fuzz.trapmf(u_traf, [0, 0, 2.5, 4])
    traf_temp["medio"] = fuzz.trimf(u_traf, [3.5, 5, 6.5])
    traf_temp["alto"] = fuzz.trapmf(u_traf, [6, 8, 10, 10])

    return {
        "hora": hora_temp,
        "clima": clima_temp,
        "dia": dia_temp,
        "trafico": traf_temp,
    }
