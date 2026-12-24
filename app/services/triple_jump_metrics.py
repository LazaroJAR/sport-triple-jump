"""Cálculo de los indicadores derivados de un intento de salto triple.

Función pura, sin acceso a BD y sin lanzar errores por datos incompletos: cada indicador se calcula solo si existen
todos los datos que necesita; si no, queda en None. Las magnitudes medidas (DSO, dPdes, pasos, velocidades, y por cada
fase —brinco, paso, salto— tiempos de contacto y vuelo, velocidades, distancia y ángulo) se guardan tal cual.

Fórmulas (el documento de indicadores no las incluye; son relaciones directas entre las magnitudes medidas):
  DEff = DSO + dPdes
  Paso medio = media(S-3, S-2, S-1) ; Progresión = S-1 − S-3
  V_máx aproximación = máx(V-3, V-2, V-1) ; Ganancia = V-1 − V-3
  vR_fase = √(vH² + vV²)
  Pérdida de velocidad resultante de una fase = vR_anterior − vR_fase ; en % = pérdida / vR_anterior × 100
      (la referencia del brinco es V-1, la del paso es vR_brinco y la del salto es vR_paso)
  Distancia relativa de la fase (%) = d_fase / DEff × 100
"""

import math

PHASES = ("hop", "step", "jump")


def _f(x) -> float | None:
    return None if x is None else float(x)


def _all(*xs) -> bool:
    return all(x is not None for x in xs)


def compute_attempt_metrics(
    *,
    distance_cm=None,
    foot_to_board_m=None,
    s_m3_m=None,
    s_m2_m=None,
    s_m1_m=None,
    v_m3_ms=None,
    v_m2_ms=None,
    v_m1_ms=None,
    hop_horizontal_ms=None,
    hop_vertical_ms=None,
    hop_distance_m=None,
    step_horizontal_ms=None,
    step_vertical_ms=None,
    step_distance_m=None,
    jump_horizontal_ms=None,
    jump_vertical_ms=None,
    jump_distance_m=None,
) -> dict:
    """Devuelve los indicadores derivados (float o None) de un intento."""
    dso = None if distance_cm is None else distance_cm / 100
    dpd = _f(foot_to_board_m)
    steps = [_f(s_m3_m), _f(s_m2_m), _f(s_m1_m)]
    speeds = [_f(v_m3_ms), _f(v_m2_ms), _f(v_m1_ms)]
    deff = dso + dpd if _all(dso, dpd) else None

    out = {
        "effective_distance_m": deff,
        "mean_step_length_m": sum(steps) / 3 if _all(*steps) else None,
        "step_progression_m": steps[2] - steps[0] if _all(steps[0], steps[2]) else None,
        "v_approach_max_ms": max(speeds) if _all(*speeds) else None,
        "approach_speed_gain_ms": speeds[2] - speeds[0] if _all(speeds[0], speeds[2]) else None,
    }

    comps = {
        "hop": (_f(hop_horizontal_ms), _f(hop_vertical_ms), _f(hop_distance_m)),
        "step": (_f(step_horizontal_ms), _f(step_vertical_ms), _f(step_distance_m)),
        "jump": (_f(jump_horizontal_ms), _f(jump_vertical_ms), _f(jump_distance_m)),
    }
    prev = speeds[2]  # la referencia del brinco es la última velocidad de aproximación (V-1)
    for ph in PHASES:
        h, v, d = comps[ph]
        vr = math.hypot(h, v) if _all(h, v) else None
        out[f"{ph}_v_res_ms"] = vr
        out[f"{ph}_speed_loss_ms"] = prev - vr if _all(prev, vr) else None
        out[f"{ph}_speed_loss_pct"] = (prev - vr) / prev * 100 if _all(prev, vr) and prev > 0 else None
        out[f"{ph}_rel_distance_pct"] = d / deff * 100 if _all(d, deff) and deff > 0 else None
        prev = vr  # si falta esta fase, la siguiente no tiene referencia y queda nula
    return out


def has_any(metrics: dict) -> bool:
    return any(v is not None for v in metrics.values())


__all__ = ["compute_attempt_metrics", "has_any"]
