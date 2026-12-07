from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from app.schemas.esquema_ea import DiagramaEA
from app.services.extractor import extraer_diagrama_desde_pdf
from app.services.comparador import comparar_diagramas_ea
from app.rules.reglas_sintacticas import evaluar_reglas_sintacticas

router = APIRouter(prefix="/api/diagramas", tags=["Diagramas E-A"])

class SolicitudComparacion(BaseModel):
    diagrama_a: DiagramaEA
    diagrama_b: DiagramaEA
    alpha: float = 0.5

@router.post("/extraer", response_model=DiagramaEA)
async def extraer_diagrama(archivo: UploadFile = File(...)):
    """Recibe un archivo PDF y devuelve su representación computacional M = (E, A, R, C, P)."""
    if not archivo.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="El archivo debe estar en formato PDF.")

    contenido = await archivo.read()
    try:
        resultado = extraer_diagrama_desde_pdf(contenido, archivo.filename)
        return resultado
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al procesar el PDF: {str(e)}")

@router.post("/validar-sintaxis")
async def validar_sintaxis(diagrama: DiagramaEA):
    """Aplica las reglas sintácticas SIN-01, SIN-02 y SIN-03 sobre un DiagramaEA."""
    return evaluar_reglas_sintacticas(diagrama)

@router.post("/comparar")
async def comparar_diagramas(solicitud: SolicitudComparacion):
    """Compara dos diagramas E-A y genera métricas y retroalimentación explicable."""
    return comparar_diagramas_ea(
        solicitud.diagrama_a,
        solicitud.diagrama_b,
        solicitud.alpha
    )