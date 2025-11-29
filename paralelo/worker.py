# paralelo/worker.py
"""
Worker para ejecución en paralelo.
Se asegura que las funciones sean picklables (top-level).
"""
from fuzzy.sistema import SistemaDifuso

# Para evitar reconstrucción costoso de objetos por cada llamado, podemos crear
# un sistema por proceso (si se ejecuta vía Pool, cada proceso importará este módulo).
_sistema = None

def _ensure_sistema():
    global _sistema
    if _sistema is None:
        _sistema = SistemaDifuso()
    return _sistema

def simular_caso(args):
    """
    args: (hora_val, clima_val, dia_val)
    retorna (hora, clima, dia, valor, etiqueta)
    """
    hora_val, clima_val, dia_val = args
    sistema = _ensure_sistema()
    valor, etiqueta = sistema.predecir(hora_val, clima_val, dia_val)
    return (hora_val, clima_val, dia_val, valor, etiqueta)
