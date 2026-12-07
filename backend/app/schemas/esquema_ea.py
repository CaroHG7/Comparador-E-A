from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class Atributo(BaseModel):
    id: str = Field(..., description="Identificador único interno del atributo (ej. attr_1)")
    nombre: str = Field(..., description="Etiqueta textual del atributo (ej. 'fecha de nacimiento')")
    tipo: Literal[
        "simple",
        "llave_primaria",
        "multivaluado",
        "compuesto",
        "derivado"
    ] = Field(default="simple", description="Clasificación del atributo según la notación Chen")
    propietario_id: str = Field(..., description="ID de la entidad o asociación a la que pertenece")
    subatributos: Optional[List["Atributo"]] = Field(
        default=None,
        description="Lista de subatributos en caso de ser un atributo compuesto"
    )


class Entidad(BaseModel):
    id: str = Field(..., description="Identificador único interno de la entidad (ej. ent_1)")
    nombre: str = Field(..., description="Nombre de la entidad (ej. 'PELICULA', 'DIRECTOR')")
    tipo: Literal["fuerte", "debil"] = Field(
        default="fuerte",
        description="Indica si es entidad fuerte (rectángulo simple) o débil (doble rectángulo)"
    )


class Participacion(BaseModel):
    entidad_id: str = Field(..., description="ID de la entidad que participa en la asociación")
    cardinalidad: Literal["1", "N", "M"] = Field(
        ...,
        description="Cardinalidad máxima de la entidad en la asociación (1, N o M)"
    )
    participacion: Literal["total", "parcial"] = Field(
        default="parcial",
        description="Restricción de participación (línea doble = total, línea simple = parcial)"
    )
    rol: Optional[str] = Field(
        default=None,
        description="Etiqueta opcional del rol que desempeña la entidad en la asociación"
    )


class Asociacion(BaseModel):
    id: str = Field(..., description="Identificador único interno de la asociación (ej. rel_1)")
    nombre: str = Field(..., description="Verbo o etiqueta de la asociación (ej. 'dirige', 'interpreta')")
    tipo: Literal["normal", "identificadora"] = Field(
        default="normal",
        description="Indica si es asociación normal (rombo simple) o identificadora (doble rombo)"
    )
    grado: Literal["unaria", "binaria", "ternaria", "n-aria"] = Field(
        default="binaria",
        description="Número de entidades que participan en la asociación"
    )
    participantes: List[Participacion] = Field(
        default_factory=list,
        description="Lista de entidades conectadas a esta asociación con sus respectivas cardinalidades"
    )


class DiagramaEA(BaseModel):
    nombre_archivo: str = Field(..., description="Nombre del archivo PDF origen")
    entidades: List[Entidad] = Field(default_factory=list, description="Conjunto E de entidades")
    atributos: List[Atributo] = Field(default_factory=list, description="Conjunto A de atributos")
    asociaciones: List[Asociacion] = Field(default_factory=list, description="Conjunto R de asociaciones y restricciones")