from typing import Dict, Any
from app.schemas.esquema_ea import DiagramaEA
from app.rules.reglas_sintacticas import evaluar_reglas_sintacticas
from app.rules.reglas_semanticas import evaluar_reglas_semanticas
from app.rules.reglas_estructurales import evaluar_reglas_estructurales


def comparar_diagramas_ea(
    diag_a: DiagramaEA,
    diag_b: DiagramaEA,
    alpha: float = 0.5
) -> Dict[str, Any]:
    # 1. validación sintáctica (SIN-01 a SIN-03)
    sintaxis_a = evaluar_reglas_sintacticas(diag_a)
    sintaxis_b = evaluar_reglas_sintacticas(diag_b)

    # 2. comparación semántica (SEM-01 a SEM-05)
    semantica = evaluar_reglas_semanticas(diag_a, diag_b)
    corr_ent = semantica["correspondencias_entidades"]
    corr_rel = semantica["correspondencias_asociaciones"]

    total_conceptos_a = len(diag_a.entidades) + len(diag_a.asociaciones)
    total_conceptos_b = len(diag_b.entidades) + len(diag_b.asociaciones)
    max_conceptos = max(total_conceptos_a, total_conceptos_b, 1)
    s_sem = round((len(corr_ent) + len(corr_rel)) / max_conceptos, 4)
    s_sem = min(s_sem, 1.0)

    # 3. comparación estructural (EST-01 a EST-05)
    estructura = evaluar_reglas_estructurales(diag_a, diag_b, corr_ent, corr_rel)
    coincidencias_est = estructura["coincidencias_estructurales"]
    observaciones_est = estructura["observaciones_estructurales"]

    total_verificaciones_est = len(coincidencias_est) + len(observaciones_est)
    s_est = round(len(coincidencias_est) / total_verificaciones_est, 4) if total_verificaciones_est > 0 else 1.0

    s_mixta = round((alpha * s_sem) + ((1 - alpha) * s_est), 4)

    resumen_explicativo = (
        f"Se compararon '{diag_a.nombre_archivo}' ({len(diag_a.entidades)} entidades, "
        f"{len(diag_a.asociaciones)} asociaciones) y '{diag_b.nombre_archivo}' "
        f"({len(diag_b.entidades)} entidades, {len(diag_b.asociaciones)} asociaciones). "
        f"Se identificaron {len(corr_ent)} correspondencias de entidades y {len(corr_rel)} de asociaciones. "
        f"La similitud semántica (S_sem) es del {round(s_sem * 100, 1)}% y la estructural (S_est) "
        f"del {round(s_est * 100, 1)}%, obteniendo una similitud mixta global de {round(s_mixta * 100, 1)}%."
    )

    return {
        "metricas": {
            "alpha": alpha,
            "similitud_semantica": s_sem,
            "similitud_estructural": s_est,
            "similitud_mixta": s_mixta,
            "porcentaje_global": round(s_mixta * 100, 1),
        },
        "resumen_explicativo": resumen_explicativo,
        "correspondencias": {
            "entidades": corr_ent,
            "asociaciones": corr_rel,
            "estructurales": coincidencias_est,
        },
        "divergencias": {
            "sintacticas": sintaxis_a["observaciones_sintacticas"] + sintaxis_b["observaciones_sintacticas"],
            "semanticas": semantica["omisiones_y_abstracciones"],
            "estructurales": observaciones_est,
        },
    }