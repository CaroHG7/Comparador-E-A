import os
import json
import time
import pymupdf  # PyMuPDF
from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.schemas.esquema_ea import DiagramaEA

load_dotenv()


def pdf_a_imagen_bytes(pdf_bytes: bytes, zoom: float = 1.2) -> bytes:
    # convierte de PDF a imagen PNG 
    documento = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    if len(documento) == 0:
        raise ValueError("El archivo PDF está vacío.")

    pagina = documento[0]
    matriz = pymupdf.Matrix(zoom, zoom)
    pixmap = pagina.get_pixmap(matrix=matriz)
    return pixmap.tobytes("png")

def _normalizar_datos_extraidos(datos: dict, nombre_archivo: str) -> dict:
    datos["nombre_archivo"] = nombre_archivo

    for rel in datos.get("asociaciones", []):
        for part in rel.get("participantes", []):
            card = str(part.get("cardinalidad", "1")).strip().upper()
            if "M" in card:
                part["cardinalidad"] = "M"
            elif "N" in card or "*" in card:
                part["cardinalidad"] = "N"
            else:
                part["cardinalidad"] = "1"

            participacion = str(part.get("participacion", "parcial")).strip().lower()
            part["participacion"] = "total" if "total" in participacion else "parcial"

    return datos

def extraer_diagrama_desde_pdf(pdf_bytes: bytes, nombre_archivo: str) -> DiagramaEA:
    # extrae entidades, atributos, asociaciones y cardinalidades con gemini
    print(f"[1/4] Iniciando extracción de: {nombre_archivo}")
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Falta configurar GEMINI_API_KEY en el archivo backend/.env")

    imagen_png = pdf_a_imagen_bytes(pdf_bytes)
    print(f"[2/4] PDF convertido a PNG ({len(imagen_png)} bytes). Conectando con Gemini...")

    # Timeout de 25 segundos por intento para saltar rápido al modelo de repuesto si hay lentitud
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=45000)
    )

    prompt = f"""
    Analiza la imagen de este diagrama Entidad-Asociación (notación Chen) correspondiente al archivo '{nombre_archivo}'.
    Devuelve ÚNICAMENTE un objeto JSON válido con la siguiente estructura exacta (sin texto adicional ni markdown):

    {{
      "nombre_archivo": "{nombre_archivo}",
      "entidades": [
        {{"id": "ent_1", "nombre": "NOMBRE_ENTIDAD", "tipo": "fuerte"}}
      ],
      "atributos": [
        {{"id": "attr_1", "nombre": "nombre_atributo", "tipo": "llave_primaria", "propietario_id": "ent_1"}}
      ],
      "asociaciones": [
        {{
          "id": "rel_1",
          "nombre": "nombre_asociacion",
          "tipo": "normal",
          "grado": "binaria",
          "participantes": [
            {{"entidad_id": "ent_1", "cardinalidad": "1", "participacion": "parcial", "rol": null}}
          ]
        }}
      ]
    }}

    Reglas estrictas para los valores permitidos:
- En "entidades": "tipo" solo puede ser "fuerte" (rectángulo simple) o "debil" (doble rectángulo).
- En "atributos": "tipo" solo puede ser "simple", "llave_primaria" (subrayado), "multivaluado" (doble borde), "derivado" (borde punteado) o "compuesto". "propietario_id" debe coincidir con el "id" de su entidad o asociación.
- En "asociaciones": "tipo" solo puede ser "normal" (rombo simple) o "identificadora" (doble rombo). "grado" solo puede ser "unaria", "binaria", "ternaria" o "n-aria".
- En "participantes": "cardinalidad" solo puede ser "1", "N" o "M". "participacion" solo puede ser "total" (doble línea) o "parcial" (línea simple).

    No inventes elementos que no estén en el diagrama.
    """

   
    modelos_disponibles = [
        "gemini-3.5-flash-lite",  # Modelo ligero de respaldo
        "gemini-3.8-flash",       # Modelo recomendado por la API  
        "gemini-2.5-flash",       # Segundo respaldo
    ]

    ultimo_error = None

    for intento, modelo in enumerate(modelos_disponibles, start=1):
        try:
            print(f"[3/4] Intento {intento} - Enviando imagen a {modelo}...")
            respuesta = client.models.generate_content(
                model=modelo,
                contents=[
                    types.Part.from_bytes(data=imagen_png, mime_type="image/png"),
                    prompt,
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.0,
                ),
            )
            print("[4/4] Respuesta recibida. Normalizando y validando esquema Pydantic...")
            datos_crudos = json.loads(respuesta.text)
            datos_limpios = _normalizar_datos_extraidos(datos_crudos, nombre_archivo)
            diagrama_extraido = DiagramaEA.model_validate(datos_limpios)
            print("¡Extracción completada con éxito!")
            return diagrama_extraido
        except Exception as e:
            ultimo_error = e
            print(f"Aviso en intento {intento} ({modelo}): {e}")
            time.sleep(1)

    raise RuntimeError(f"No se pudo completar la extracción tras reintentos: {ultimo_error}")