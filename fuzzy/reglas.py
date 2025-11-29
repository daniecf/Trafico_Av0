# fuzzy/reglas.py
"""
Define las reglas difusas en un formato sencillo:
Cada regla es una tupla (antecedentes, consecuente)
- antecedentes: lista de condiciones (variable, etiqueta)
- consecuente: (variable_salida, etiqueta_salida)
Por ejemplo:
([("hora","pico_manana"), ("dia","laboral")], ("trafico","alto"))
"""

def reglas_base():
    reglas = []

    # Regla 1: Si es hora pico de la mañana y es día laboral => tráfico alto
    reglas.append(([("hora", "pico_manana"), ("dia", "laboral")], ("trafico", "alto")))

    # Regla 2: Si es tardes y día laboral y clima lluvioso => tráfico medio/alto
    reglas.append(([("hora", "tarde"), ("dia", "laboral"), ("clima", "lluvioso")], ("trafico", "alto")))

    # Regla 3: Si es noche y fin de semana => tráfico bajo
    reglas.append(([("hora", "noche"), ("dia", "fin_semana")], ("trafico", "bajo")))

    # Regla 4: Si clima es lluvioso => más tendencia a tráfico medio/alto
    reglas.append(([("clima", "lluvioso")], ("trafico", "medio")))

    # Regla 5: Si clima soleado y día laboral pero fuera de pico => tráfico medio
    reglas.append(([("clima", "soleado"), ("dia", "laboral"), ("hora", "temprano")], ("trafico", "medio")))

    # Regla 6: fallback: si no aplica nada, tráfico medio (puede verse como regla por defecto)
    reglas.append(([], ("trafico", "medio")))

    return reglas
