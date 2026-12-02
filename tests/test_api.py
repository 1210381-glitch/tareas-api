from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.main import Tarea, app, dias_restantes, reiniciar

client = TestClient(app)

TAREA = {"titulo": "Ensayo de historia", "materia": "Historia", "fecha_entrega": "2026-12-10"}


@pytest.fixture(autouse=True)
def limpiar():
    reiniciar()


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_crear_tarea():
    r = client.post("/tareas", json=TAREA)
    assert r.status_code == 201
    assert r.json()["id"] == 1
    assert r.json()["completada"] is False


def test_titulo_muy_corto_es_rechazado():
    r = client.post("/tareas", json={**TAREA, "titulo": "ab"})
    assert r.status_code == 422


def test_listar_ordena_por_fecha():
    client.post("/tareas", json={**TAREA, "fecha_entrega": "2026-12-20"})
    client.post("/tareas", json={**TAREA, "fecha_entrega": "2026-12-05"})
    fechas = [t["fecha_entrega"] for t in client.get("/tareas").json()]
    assert fechas == ["2026-12-05", "2026-12-20"]


def test_completar_y_filtrar_pendientes():
    client.post("/tareas", json=TAREA)
    client.post("/tareas", json=TAREA)
    assert client.patch("/tareas/1/completar").json()["completada"] is True
    pendientes = client.get("/tareas", params={"pendientes": True}).json()
    assert [t["id"] for t in pendientes] == [2]


def test_obtener_inexistente_da_404():
    assert client.get("/tareas/99").status_code == 404


def test_eliminar():
    client.post("/tareas", json=TAREA)
    assert client.delete("/tareas/1").status_code == 204
    assert client.get("/tareas/1").status_code == 404


def test_pagina_inicio_muestra_version():
    r = client.get("/")
    assert "TareasAPI" in r.text


def test_dias_restantes():
    tarea = Tarea(id=1, titulo="Maqueta", materia="Física", fecha_entrega=date(2026, 12, 10))
    assert dias_restantes(tarea, hoy=date(2026, 12, 2)) == 8
    assert dias_restantes(tarea, hoy=date(2026, 12, 12)) == -2
