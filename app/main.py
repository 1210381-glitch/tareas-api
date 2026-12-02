"""TareasAPI: gestor sencillo de tareas escolares.

Proyecto de ejemplo para el taller de CI/CD.
Los datos se guardan en memoria para mantenerlo simple.
"""

import os
from datetime import date

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

VERSION = os.getenv("APP_VERSION", "dev")

app = FastAPI(title="TareasAPI", version=VERSION)


class TareaNueva(BaseModel):
    titulo: str = Field(min_length=3, max_length=100)
    materia: str = Field(min_length=2, max_length=50)
    fecha_entrega: date


class Tarea(TareaNueva):
    id: int
    completada: bool = False


_tareas: dict[int, Tarea] = {}
_siguiente_id = 1


def reiniciar() -> None:
    """Vacía el almacén (lo usan las pruebas)."""
    global _siguiente_id
    _tareas.clear()
    _siguiente_id = 1


def dias_restantes(tarea: Tarea, hoy: date | None = None) -> int:
    """Días que faltan para la entrega (negativo si ya venció)."""
    hoy = hoy or date.today()
    return (tarea.fecha_entrega - hoy).days


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": VERSION}


@app.get("/tareas", response_model=list[Tarea])
def listar(pendientes: bool = False) -> list[Tarea]:
    tareas = sorted(_tareas.values(), key=lambda t: t.fecha_entrega)
    if pendientes:
        tareas = [t for t in tareas if not t.completada]
    return tareas


@app.post("/tareas", response_model=Tarea, status_code=201)
def crear(datos: TareaNueva) -> Tarea:
    global _siguiente_id
    tarea = Tarea(id=_siguiente_id, **datos.model_dump())
    _tareas[tarea.id] = tarea
    _siguiente_id += 1
    return tarea


def _buscar(tarea_id: int) -> Tarea:
    if tarea_id not in _tareas:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    return _tareas[tarea_id]


@app.get("/tareas/{tarea_id}", response_model=Tarea)
def obtener(tarea_id: int) -> Tarea:
    return _buscar(tarea_id)


@app.patch("/tareas/{tarea_id}/completar", response_model=Tarea)
def completar(tarea_id: int) -> Tarea:
    tarea = _buscar(tarea_id)
    tarea.completada = True
    return tarea


@app.delete("/tareas/{tarea_id}", status_code=204)
def eliminar(tarea_id: int) -> None:
    _buscar(tarea_id)
    del _tareas[tarea_id]


@app.get("/", response_class=HTMLResponse)
def inicio() -> str:
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>TareasAPI</title>
<style>body{{font-family:system-ui;max-width:640px;margin:40px auto;padding:0 16px}}
code{{background:#eee;padding:2px 6px;border-radius:4px}}</style></head>
<body><h1>📚 TareasAPI — [tu equipo]</h1>
<p>Versión desplegada: <code>{VERSION}</code></p>
<p>Documentación interactiva: <a href="/docs">/docs</a></p>
</body></html>"""
