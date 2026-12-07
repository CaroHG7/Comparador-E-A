from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.rutas_diagramas import router as diagramas_router

app = FastAPI(title="Comparador Semántico E-A")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(diagramas_router)


@app.get("/")
def inicio():
    return {"estado": "Backend de tesis funcionando correctamente"}