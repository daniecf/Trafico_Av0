# fuzzy/sistema.py
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

from .variables import crear_universos, funciones_pertenencia
from .reglas import reglas_base

class SistemaDifuso:
    def __init__(self):
        self.universos = crear_universos()
        self.mfs = funciones_pertenencia(self.universos)
        self._construir_control()

    def _construir_control(self):
        # Construimos objetos ctrl.Antecedent / Consequent usando universos
        hora = ctrl.Antecedent(self.universos["hora"], 'hora')
        clima = ctrl.Antecedent(self.universos["clima"], 'clima')
        dia = ctrl.Antecedent(self.universos["dia"], 'dia')
        traf = ctrl.Consequent(self.universos["trafico"], 'trafico')

        # Asignamos las mfs
        # hora
        for name, arr in self.mfs["hora"].items():
            hora[name] = arr
        for name, arr in self.mfs["clima"].items():
            clima[name] = arr
        for name, arr in self.mfs["dia"].items():
            dia[name] = arr
        for name, arr in self.mfs["trafico"].items():
            traf[name] = arr

        # Guardamos para uso externo
        self.hora = hora
        self.clima = clima
        self.dia = dia
        self.trafico = traf

        # Construir reglas
        reglas_def = reglas_base()
        reglas_ctrl = []
        for antecedentes, consecuente in reglas_def:
            # cada antecedente es (var, etiqueta)
            if antecedentes:
                # construir expresión booleana
                expr = None
                for varname, etiqueta in antecedentes:
                    variable = getattr(self, varname)
                    cond = variable[etiqueta]
                    expr = cond if expr is None else expr & cond
                # consecuente
                var_out, etiqueta_out = consecuente
                rule = ctrl.Rule(expr, getattr(self, var_out)[etiqueta_out])
            else:
                # regla por defecto (si no hay antecedente, es always true)
                # en scikit-fuzzy, no hay Rule(always), así que la recreamos usando
                # un antecedente que siempre sea verdadero: por ejemplo hora HIGH (max)
                # Para simplicidad: usamos hora['noche'] | hora['pico_manana'] ... -> abarque universo
                expr = (self.hora['temprano'] | self.hora['pico_manana'] | self.hora['tarde'] | self.hora['noche'])
                var_out, etiqueta_out = consecuente
                rule = ctrl.Rule(expr, getattr(self, var_out)[etiqueta_out])
            reglas_ctrl.append(rule)

        sistema_ctrl = ctrl.ControlSystem(reglas_ctrl)
        self.sistema_ctrl = ctrl.ControlSystem(reglas_ctrl)


    def predecir(self, hora_val, clima_val, dia_val):
        # Crear simulador nuevo en cada predicción
        simulador = ctrl.ControlSystemSimulation(self.sistema_ctrl)

        simulador.input['hora'] = float(hora_val)
        simulador.input['clima'] = float(clima_val)
        simulador.input['dia'] = float(dia_val)

        try:
            simulador.compute()
        except Exception as e:
            raise RuntimeError(f"Error en cálculo difuso: {e}")

        if 'trafico' not in simulador.output:
            raise RuntimeError("El sistema difuso no produjo salida 'trafico'. Verifica reglas o universos.")

        resultado = float(simulador.output['trafico'])

        # calcular pertenencias finales
        mf_vals = {}
        for name, arr in self.mfs['trafico'].items():
            mf_vals[name] = fuzz.interp_membership(self.universos['trafico'], arr, resultado)

        etiqueta = max(mf_vals.items(), key=lambda x: x[1])[0]
        return resultado, etiqueta

