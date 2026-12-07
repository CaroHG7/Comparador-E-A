from typing import List, Dict, Any
from app.schemas.esquema_ea import DiagramaEA
from app.rules.reglas_semanticas import calcular_similitud_terminologica


def evaluar_reglas_estructurales(
    diag_a: DiagramaEA,
    diag_b: DiagramaEA,
    correspondencias_entidades: List[Dict[str, Any]],
    correspondencias_asociaciones: List[Dict[str, Any]],
) -> Dict[str, Any]:
   
    observaciones_estructurales = []
    coincidencias_estructurales = []

    mapa_ent_a_a_b = {
        c["entidad_a"]["id"]: c["entidad_b"]["id"] for c in correspondencias_entidades
    }
    mapa_nombres_a = {e.id: e.nombre for e in diag_a.entidades}
    mapa_nombres_b = {e.id: e.nombre for e in diag_b.entidades}

    # EST-01 y EST-04: Correspondencia de tipos de atributos e identificadores 
    for corr in correspondencias_entidades:
        ent_a = corr["entidad_a"]
        ent_b = corr["entidad_b"]

        attrs_a = [a for a in diag_a.atributos if a.propietario_id == ent_a["id"]]
        attrs_b = [a for a in diag_b.atributos if a.propietario_id == ent_b["id"]]
        attrs_b_usados = set()

        for attr_a in attrs_a:
            mejor_attr_b = None
            mejor_sim = 0.0
            for attr_b in attrs_b:
                if attr_b.id in attrs_b_usados:
                    continue
                sim, _ = calcular_similitud_terminologica(attr_a.nombre, attr_b.nombre)
                if sim > mejor_sim and sim >= 0.75:
                    mejor_sim = sim
                    mejor_attr_b = attr_b

            if mejor_attr_b:
                attrs_b_usados.add(mejor_attr_b.id)
                # EST-04 (si alguno es llave primaria y el otro no)
                if (attr_a.tipo == "llave_primaria") != (mejor_attr_b.tipo == "llave_primaria"):
                    observaciones_estructurales.append({
                        "regla": "EST-04",
                        "categoria": "identificadores",
                        "elementos": f"{ent_a['nombre']}.{attr_a.nombre} vs {ent_b['nombre']}.{mejor_attr_b.nombre}",
                        "mensaje": (
                            f"Diferencia en identificador (EST-04): en {diag_a.nombre_archivo}, "
                            f"'{attr_a.nombre}' es de tipo '{attr_a.tipo}', mientras que en "
                            f"{diag_b.nombre_archivo}, '{mejor_attr_b.nombre}' es '{mejor_attr_b.tipo}'."
                        ),
                    })
                # EST-01 (diferencia de tipo de atributo: simple vs multivaluado/derivado)
                elif attr_a.tipo != mejor_attr_b.tipo:
                    observaciones_estructurales.append({
                        "regla": "EST-01",
                        "categoria": "tipo_atributo",
                        "elementos": f"{ent_a['nombre']}.{attr_a.nombre} vs {ent_b['nombre']}.{mejor_attr_b.nombre}",
                        "mensaje": (
                            f"Diferencia en propiedad de atributo (EST-01): '{attr_a.nombre}' en "
                            f"{ent_a['nombre']} es '{attr_a.tipo}', pero en {ent_b['nombre']} "
                            f"se modeló como '{mejor_attr_b.tipo}'."
                        ),
                    })
                else:
                    coincidencias_estructurales.append({
                        "regla": "EST-04" if attr_a.tipo == "llave_primaria" else "EST-01",
                        "descripcion": (
                            f"Atributo equivalente en {ent_a['nombre']}/{ent_b['nombre']}: "
                            f"'{attr_a.nombre}' ↔ '{mejor_attr_b.nombre}' ({attr_a.tipo})."
                        ),
                    })
            else:
                observaciones_estructurales.append({
                    "regla": "EST-01",
                    "categoria": "atributo_sin_par",
                    "elementos": f"{ent_a['nombre']}.{attr_a.nombre}",
                    "mensaje": (
                        f"Atributo adicional en {diag_a.nombre_archivo} (EST-01): la entidad "
                        f"'{ent_a['nombre']}' posee el atributo '{attr_a.nombre}' ({attr_a.tipo}), "
                        f"sin equivalente en '{ent_b['nombre']}' de {diag_b.nombre_archivo}."
                    ),
                })

        # Atributos restantes en B sin pareja en A
        for attr_b in attrs_b:
            if attr_b.id not in attrs_b_usados:
                observaciones_estructurales.append({
                    "regla": "EST-01",
                    "categoria": "atributo_sin_par",
                    "elementos": f"{ent_b['nombre']}.{attr_b.nombre}",
                    "mensaje": (
                        f"Atributo adicional en {diag_b.nombre_archivo} (EST-01): la entidad "
                        f"'{ent_b['nombre']}' posee el atributo '{attr_b.nombre}' ({attr_b.tipo}), "
                        f"sin equivalente en '{ent_a['nombre']}' de {diag_a.nombre_archivo}."
                    ),
                })

    # EST-02 y EST-03: Correspondencia de tipo de asociaciones, grado, cardinalidad y participación
    mapa_rel_a = {r.id: r for r in diag_a.asociaciones}
    mapa_rel_b = {r.id: r for r in diag_b.asociaciones}

    for corr_rel in correspondencias_asociaciones:
        rel_a = mapa_rel_a[corr_rel["asociacion_a"]["id"]]
        rel_b = mapa_rel_b[corr_rel["asociacion_b"]["id"]]

        # EST-02: Grado de asociación
        if rel_a.grado != rel_b.grado:
            observaciones_estructurales.append({
                "regla": "EST-02",
                "categoria": "grado_asociacion",
                "elementos": f"{rel_a.nombre} vs {rel_b.nombre}",
                "mensaje": (
                    f"Diferencia en grado de asociación (EST-02): '{rel_a.nombre}' en "
                    f"{diag_a.nombre_archivo} es {rel_a.grado}, mientras que '{rel_b.nombre}' "
                    f"en {diag_b.nombre_archivo} es {rel_b.grado}."
                ),
            })

        # EST-03: Cardinalidades y participación por entidad equivalente
        part_b_por_entidad = {p.entidad_id: p for p in rel_b.participantes}
        for part_a in rel_a.participantes:
            ent_b_equiv_id = mapa_ent_a_a_b.get(part_a.entidad_id)
            nombre_ent_a = mapa_nombres_a.get(part_a.entidad_id, part_a.entidad_id)

            if ent_b_equiv_id and ent_b_equiv_id in part_b_por_entidad:
                part_b = part_b_por_entidad[ent_b_equiv_id]
                nombre_ent_b = mapa_nombres_b.get(ent_b_equiv_id, ent_b_equiv_id)

                if part_a.cardinalidad != part_b.cardinalidad:
                    observaciones_estructurales.append({
                        "regla": "EST-03",
                        "categoria": "cardinalidad",
                        "elementos": f"{rel_a.nombre} ({nombre_ent_a}) vs {rel_b.nombre} ({nombre_ent_b})",
                        "mensaje": (
                            f"Diferencia de cardinalidad (EST-03) en la asociación '{rel_a.nombre}' ↔ '{rel_b.nombre}': "
                            f"para '{nombre_ent_a}' en {diag_a.nombre_archivo} la cardinalidad es '{part_a.cardinalidad}', "
                            f"mientras que para '{nombre_ent_b}' en {diag_b.nombre_archivo} es '{part_b.cardinalidad}'."
                        ),
                    })

                if part_a.participacion != part_b.participacion:
                    observaciones_estructurales.append({
                        "regla": "EST-03",
                        "categoria": "participacion",
                        "elementos": f"{rel_a.nombre} ({nombre_ent_a}) vs {rel_b.nombre} ({nombre_ent_b})",
                        "mensaje": (
                            f"Diferencia de participación (EST-03) en '{rel_a.nombre}' ↔ '{rel_b.nombre}': "
                            f"'{nombre_ent_a}' tiene participación {part_a.participacion} en {diag_a.nombre_archivo}, "
                            f"pero {part_b.participacion} en {diag_b.nombre_archivo}."
                        ),
                    })
            else:
                observaciones_estructurales.append({
                    "regla": "EST-02",
                    "categoria": "participante_divergente",
                    "elementos": f"{rel_a.nombre} -> {nombre_ent_a}",
                    "mensaje": (
                        f"Divergencia de conexión (EST-02): la entidad '{nombre_ent_a}' participa en "
                        f"'{rel_a.nombre}' ({diag_a.nombre_archivo}), pero su equivalente no está "
                        f"conectada a '{rel_b.nombre}' ({diag_b.nombre_archivo})."
                    ),
                })

    # EST-05: Conectividad de elementos (entidades aisladas) 
    for diag, etiqueta in [(diag_a, "Diagrama A"), (diag_b, "Diagrama B")]:
        conectadas = {
            p.entidad_id
            for rel in diag.asociaciones
            for p in rel.participantes
        }
        for ent in diag.entidades:
            if ent.id not in conectadas:
                observaciones_estructurales.append({
                    "regla": "EST-05",
                    "categoria": "elemento_aislado",
                    "elementos": f"{etiqueta}: {ent.nombre}",
                    "mensaje": (
                        f"Elemento aislado (EST-05): la entidad '{ent.nombre}' en {diag.nombre_archivo} "
                        f"no participa en ninguna asociación."
                    ),
                })

    return {
        "coincidencias_estructurales": coincidencias_estructurales,
        "observaciones_estructurales": observaciones_estructurales,
    }