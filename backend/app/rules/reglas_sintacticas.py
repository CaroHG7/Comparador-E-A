import unicodedata
from typing import List, Dict, Any
from app.schemas.esquema_ea import DiagramaEA


def normalizar_texto(texto: str) -> str:
    #SIN-01: Normaliza eliminando espacios extra, convirtiendo a minúsculas y removiendo acentos
    if not texto:
        return ""
    texto_limpio = " ".join(texto.strip().lower().split())
    texto_sin_acentos = "".join(
        c for c in unicodedata.normalize("NFD", texto_limpio)
        if unicodedata.category(c) != "Mn"
    )
    return texto_sin_acentos


def aplicar_sin_01(diagrama: DiagramaEA) -> Dict[str, Any]:
    #SIN-01: Normalización de denominaciones
    entidades_norm = {
        ent.id: {
            "original": ent.nombre,
            "normalizado": normalizar_texto(ent.nombre)
        }
        for ent in diagrama.entidades
    }
    atributos_norm = {
        attr.id: {
            "original": attr.nombre,
            "normalizado": normalizar_texto(attr.nombre),
            "propietario_id": attr.propietario_id
        }
        for attr in diagrama.atributos
    }
    asociaciones_norm = {
        rel.id: {
            "original": rel.nombre,
            "normalizado": normalizar_texto(rel.nombre)
        }
        for rel in diagrama.asociaciones
    }
    return {
        "entidades": entidades_norm,
        "atributos": atributos_norm,
        "asociaciones": asociaciones_norm
    }


def aplicar_sin_02(diagrama: DiagramaEA) -> List[Dict[str, str]]:
    # SIN-02: Validación de nombres e identificadores = Detecta elementos sin denominación o etiquetas duplicadas
    hallazgos = []

    # 1. Validar entidades sin nombre o duplicadas
    nombres_entidades = {}
    for ent in diagrama.entidades:
        norm = normalizar_texto(ent.nombre)
        if not norm:
            hallazgos.append({
                "regla": "SIN-02",
                "elemento_id": ent.id,
                "tipo_elemento": "entidad",
                "mensaje": f"La entidad '{ent.id}' carece de denominación textual."
            })
        elif norm in nombres_entidades:
            hallazgos.append({
                "regla": "SIN-02",
                "elemento_id": ent.id,
                "tipo_elemento": "entidad",
                "mensaje": (
                    f"Denominación duplicada: la entidad '{ent.nombre}' comparte nombre normalizado "
                    f"con '{nombres_entidades[norm]}'."
                )
            })
        else:
            nombres_entidades[norm] = ent.nombre

    # 2. Validar atributos duplicados dentro de una misma entidad/asociación
    atributos_por_propietario: Dict[str, Dict[str, str]] = {}
    for attr in diagrama.atributos:
        norm = normalizar_texto(attr.nombre)
        prop_id = attr.propietario_id
        atributos_por_propietario.setdefault(prop_id, {})

        if not norm:
            hallazgos.append({
                "regla": "SIN-02",
                "elemento_id": attr.id,
                "tipo_elemento": "atributo",
                "mensaje": f"El atributo '{attr.id}' (propietario {prop_id}) no tiene nombre."
            })
        elif norm in atributos_por_propietario[prop_id]:
            hallazgos.append({
                "regla": "SIN-02",
                "elemento_id": attr.id,
                "tipo_elemento": "atributo",
                "mensaje": (
                    f"Atributo duplicado '{attr.nombre}' dentro del mismo elemento '{prop_id}'."
                )
            })
        else:
            atributos_por_propietario[prop_id][norm] = attr.nombre

    return hallazgos


def aplicar_sin_03(diagrama: DiagramaEA) -> List[Dict[str, str]]:
    """SIN-03: Completitud de la notación.
    Identifica omisiones de representación (entidades fuertes sin llave primaria,
    asociaciones sin etiqueta o sin cardinalidades completas)"""
    hallazgos = []

    # 1. Verificar que entidades fuertes cuenten con al menos una llave primaria
    llaves_por_entidad = {
        attr.propietario_id
        for attr in diagrama.atributos
        if attr.tipo == "llave_primaria"
    }
    for ent in diagrama.entidades:
        if ent.tipo == "fuerte" and ent.id not in llaves_por_entidad:
            hallazgos.append({
                "regla": "SIN-03",
                "elemento_id": ent.id,
                "tipo_elemento": "entidad",
                "mensaje": (
                    f"Omisión de representación: la entidad fuerte '{ent.nombre}' no tiene "
                    f"un atributo identificador (llave primaria) marcado en el diagrama."
                )
            })

    # 2. Verificar completitud en asociaciones (nombre y participantes)
    for rel in diagrama.asociaciones:
        if not normalizar_texto(rel.nombre):
            hallazgos.append({
                "regla": "SIN-03",
                "elemento_id": rel.id,
                "tipo_elemento": "asociacion",
                "mensaje": f"La asociación '{rel.id}' no tiene verbo o etiqueta definida."
            })
        if len(rel.participantes) < 2 and rel.grado != "unaria":
            hallazgos.append({
                "regla": "SIN-03",
                "elemento_id": rel.id,
                "tipo_elemento": "asociacion",
                "mensaje": (
                    f"La asociación '{rel.nombre}' ({rel.grado}) tiene menos de dos entidades conectadas."
                )
            })

    return hallazgos


def evaluar_reglas_sintacticas(diagrama: DiagramaEA) -> Dict[str, Any]:
    # Ejecuta en conjunto SIN-01, SIN-02 y SIN-03 
    normalizacion = aplicar_sin_01(diagrama)
    observaciones_sin_02 = aplicar_sin_02(diagrama)
    observaciones_sin_03 = aplicar_sin_03(diagrama)

    return {
        "archivo": diagrama.nombre_archivo,
        "normalizacion_sin_01": normalizacion,
        "observaciones_sintacticas": observaciones_sin_02 + observaciones_sin_03
    }