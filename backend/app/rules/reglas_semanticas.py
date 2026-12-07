from typing import List, Dict, Any, Tuple
from difflib import SequenceMatcher
from app.schemas.esquema_ea import DiagramaEA, Entidad, Asociacion
from app.rules.reglas_sintacticas import normalizar_texto


# Diccionario de equivalencias 
SINONIMOS_DOMINIO = {
    "alumno": {"estudiante", "educando", "aprendiz"},
    "estudiante": {"alumno", "educando", "aprendiz"},
    "profesor": {"docente", "maestro", "instructor"},
    "docente": {"profesor", "maestro", "instructor"},
    "pelicula": {"film", "filme", "cinta", "obra"},
    "film": {"pelicula", "filme", "cinta"},
    "actor": {"interprete", "artista", "protagonista"},
    "interprete": {"actor", "artista"},
    "personaje": {"rol", "papel"},
    "director": {"realizador", "cineasta"},
    "dirige": {"realiza", "encabeza", "dirigir", "tiene", "posee"},
    "tiene": {"dirige", "posee", "cuenta con"},
    "interpreta": {"actua", "representa", "encarna", "participa"},
    "compra": {"adquiere", "solicita", "ordena"},
    "cliente": {"comprador", "usuario", "consumidor"},
    "producto": {"articulo", "item", "mercancia"},
    "ano de estreno": {"ano", "fecha de estreno", "estreno", "ano e"},
    "estreno": {"ano de estreno", "fecha de estreno"},
    "lugar de nacimiento": {"origen", "ciudad natal", "lugar nacimiento", "lugarn"},
    "lugarn": {"lugar de nacimiento", "lugar nacimiento"},
    "fecha de nacimiento": {"nacimiento", "f nacimiento", "fechan"},
    "fechan": {"fecha de nacimiento", "nacimiento"},
    "longitud": {"longitudm", "duracion"},
    "longitudm": {"longitud", "duracion"},
}


def calcular_similitud_terminologica(nombre_a: str, nombre_b: str) -> Tuple[float, str]:
    """
    Regla SEM-01: Calcula similitud terminológica entre dos denominaciones normalizadas.
    Retorna (puntuacion_0_a_1, criterio_aplicado).
    """
    norm_a = normalizar_texto(nombre_a)
    norm_b = normalizar_texto(nombre_b)

    if not norm_a or not norm_b:
        return 0.0, "sin_denominacion"

    # Coincidencia tras normalización 
    if norm_a == norm_b:
        return 1.0, "coincidencia_exacta_normalizada"

    # Singular / plural
    if norm_a.rstrip("es").rstrip("s") == norm_b.rstrip("es").rstrip("s"):
        return 0.95, "variante_singular_plural"

    # Equivalencia por sinonimos 
    if norm_b in SINONIMOS_DOMINIO.get(norm_a, set()):
        return 0.90, "equivalencia_sinonimia"

    ratio = SequenceMatcher(None, norm_a, norm_b).ratio()
    if ratio >= 0.75:
        return round(ratio, 2), "similitud_lexica_alta"

    return round(ratio, 2), "baja_similitud"


def obtener_atributos_entidad(diagrama: DiagramaEA, entidad_id: str) -> List[str]:
    return [
        normalizar_texto(attr.nombre)
        for attr in diagrama.atributos
        if attr.propietario_id == entidad_id
    ]


def calcular_similitud_contextual(
    diag_a: DiagramaEA, ent_a: Entidad,
    diag_b: DiagramaEA, ent_b: Entidad
) -> float:
    """ Regla SEM-02: Correspondencia basada en propiedades
    Mide qué tanto comparten en estructura interna dos tipos de entidades candidatas"""
    attrs_a = set(obtener_atributos_entidad(diag_a, ent_a.id))
    attrs_b = set(obtener_atributos_entidad(diag_b, ent_b.id))

    if not attrs_a and not attrs_b:
        return 0.5
    if not attrs_a or not attrs_b:
        return 0.0

    coincidencias = 0
    for a in attrs_a:
        for b in attrs_b:
            sim, _ = calcular_similitud_terminologica(a, b)
            if sim >= 0.80:
                coincidencias += 1
                break

    union = len(attrs_a | attrs_b)
    return round(coincidencias / union, 2) if union > 0 else 0.0


def evaluar_reglas_semanticas(diag_a: DiagramaEA, diag_b: DiagramaEA) -> Dict[str, Any]:
    # SEM-01 a SEM-05 comparando el Diagrama A con el Diagrama B
    
    correspondencias_entidades = []
    entidades_b_emparejadas = set()
    entidades_a_emparejadas = set()
    mapa_ent_a_a_b: Dict[str, str] = {}

    # SEM-01 y SEM-02: Emparejamiento de entidades por nombre + contexto 
    for ent_a in diag_a.entidades:
        mejor_candidata = None
        mejor_score = 0.0
        detalle_mejor = {}

        for ent_b in diag_b.entidades:
            if ent_b.id in entidades_b_emparejadas:
                continue

            sim_term, criterio_term = calcular_similitud_terminologica(ent_a.nombre, ent_b.nombre)
            sim_ctx = calcular_similitud_contextual(diag_a, ent_a, diag_b, ent_b)

            score_combinado = round((0.6 * sim_term) + (0.4 * sim_ctx), 2)

            if score_combinado > mejor_score and score_combinado >= 0.55:
                mejor_score = score_combinado
                mejor_candidata = ent_b
                detalle_mejor = {
                    "similitud_terminologica": sim_term,
                    "criterio_sem_01": criterio_term,
                    "similitud_contextual_sem_02": sim_ctx,
                    "score_combinado": score_combinado,
                }

        if mejor_candidata:
            entidades_a_emparejadas.add(ent_a.id)
            entidades_b_emparejadas.add(mejor_candidata.id)
            mapa_ent_a_a_b[ent_a.id] = mejor_candidata.id
            correspondencias_entidades.append({
                "reglas_aplicadas": ["SEM-01", "SEM-02"],
                "entidad_a": {"id": ent_a.id, "nombre": ent_a.nombre, "tipo": ent_a.tipo},
                "entidad_b": {"id": mejor_candidata.id, "nombre": mejor_candidata.nombre, "tipo": mejor_candidata.tipo},
                "metricas": detalle_mejor,
            })

    # SEM-03 y SEM-04: Detección de omisiones conceptuales y diferencias de abstracción 
    omisiones_y_abstracciones = []
    attrs_b_norm = {normalizar_texto(a.nombre): a for a in diag_b.atributos}
    attrs_a_norm = {normalizar_texto(a.nombre): a for a in diag_a.atributos}

    for ent_a in diag_a.entidades:
        if ent_a.id not in entidades_a_emparejadas:
            norm_a = normalizar_texto(ent_a.nombre)
            if norm_a in attrs_b_norm:
                omisiones_y_abstracciones.append({
                    "regla": "SEM-04",
                    "tipo": "diferencia_abstraccion",
                    "elemento": ent_a.nombre,
                    "origen": "Diagrama A",
                    "mensaje": (
                        f"Diferencia de abstracción: '{ent_a.nombre}' fue modelado como ENTIDAD en "
                        f"{diag_a.nombre_archivo}, pero aparece como ATRIBUTO en {diag_b.nombre_archivo}."
                    ),
                })
            else:
                omisiones_y_abstracciones.append({
                    "regla": "SEM-03",
                    "tipo": "omision_conceptual",
                    "elemento": ent_a.nombre,
                    "origen": "Diagrama A",
                    "mensaje": (
                        f"Elemento sin correspondencia: la entidad '{ent_a.nombre}' de "
                        f"{diag_a.nombre_archivo} no tiene contraparte identificada en {diag_b.nombre_archivo}."
                    ),
                })

    for ent_b in diag_b.entidades:
        if ent_b.id not in entidades_b_emparejadas:
            norm_b = normalizar_texto(ent_b.nombre)
            if norm_b in attrs_a_norm:
                omisiones_y_abstracciones.append({
                    "regla": "SEM-04",
                    "tipo": "diferencia_abstraccion",
                    "elemento": ent_b.nombre,
                    "origen": "Diagrama B",
                    "mensaje": (
                        f"Diferencia de abstracción: '{ent_b.nombre}' fue modelado como ENTIDAD en "
                        f"{diag_b.nombre_archivo}, pero aparece como ATRIBUTO en {diag_a.nombre_archivo}."
                    ),
                })
            else:
                omisiones_y_abstracciones.append({
                    "regla": "SEM-03",
                    "tipo": "omision_conceptual",
                    "elemento": ent_b.nombre,
                    "origen": "Diagrama B",
                    "mensaje": (
                        f"Elemento sin correspondencia: la entidad '{ent_b.nombre}' de "
                        f"{diag_b.nombre_archivo} no tiene contraparte identificada en {diag_a.nombre_archivo}."
                    ),
                })

    # SEM-05: Correspondencia entre tipos de asociaciones
    correspondencias_asociaciones = []
    asoc_b_emparejadas = set()

    for rel_a in diag_a.asociaciones:
        mejor_rel_b = None
        mejor_score_rel = 0.0
        criterio_rel = ""

        entidades_equiv_b = {
            mapa_ent_a_a_b[p.entidad_id]
            for p in rel_a.participantes
            if p.entidad_id in mapa_ent_a_a_b
        }

        for rel_b in diag_b.asociaciones:
            if rel_b.id in asoc_b_emparejadas:
                continue

            sim_term_rel, crit_term = calcular_similitud_terminologica(rel_a.nombre, rel_b.nombre)
            entidades_rel_b = {p.entidad_id for p in rel_b.participantes}

            union_extremos = entidades_equiv_b | entidades_rel_b
            sim_extremos = (
                len(entidades_equiv_b & entidades_rel_b) / len(union_extremos)
                if union_extremos else 0.0
            )

            # si conectan exactamente a las mismas entidades equivalentes, se consideran correspondientes
            if sim_extremos == 1.0 and len(entidades_equiv_b) >= 2:
                score_rel = max(sim_term_rel, 0.85)
                crit_final = (
                    crit_term if sim_term_rel >= 0.85
                    else "mismo_par_entidades_conectadas"
                )
            else:
                score_rel = round((0.6 * sim_term_rel) + (0.4 * sim_extremos), 2)
                crit_final = crit_term

            if score_rel > mejor_score_rel and score_rel >= 0.65:
                mejor_score_rel = score_rel
                mejor_rel_b = rel_b
                criterio_rel = crit_final

        if mejor_rel_b:
            asoc_b_emparejadas.add(mejor_rel_b.id)
            correspondencias_asociaciones.append({
                "regla": "SEM-05",
                "asociacion_a": {"id": rel_a.id, "nombre": rel_a.nombre, "grado": rel_a.grado},
                "asociacion_b": {"id": mejor_rel_b.id, "nombre": mejor_rel_b.nombre, "grado": mejor_rel_b.grado},
                "similitud": mejor_score_rel,
                "criterio": criterio_rel,
            })

    return {
        "correspondencias_entidades": correspondencias_entidades,
        "correspondencias_asociaciones": correspondencias_asociaciones,
        "omisiones_y_abstracciones": omisiones_y_abstracciones,
    }