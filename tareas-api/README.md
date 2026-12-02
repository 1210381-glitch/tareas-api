# 📚 TareasAPI — Proyecto de ejemplo para el taller de CI/CD

API REST sencilla para registrar tareas escolares (título, materia, fecha de entrega) y marcarlas como completadas. El proyecto es intencionalmente pequeño: lo importante es el **pipeline de CI/CD** que lo acompaña.

## Stack

| Capa | Herramienta | Para qué |
|---|---|---|
| Lenguaje / framework | Python 3.12 + FastAPI | API REST con documentación automática en `/docs` |
| Pruebas | pytest + pytest-cov | 9 pruebas, cobertura mínima exigida: 80 % |
| Calidad | Ruff | Linter y formateador |
| Contenedor | Docker | Misma imagen en CI y en producción |
| CI/CD | GitHub Actions | Orquesta todo el pipeline |
| Registro | GitHub Container Registry (GHCR) | Guarda las imágenes versionadas |
| Hosting | Render (plan gratuito) | Ejecuta la imagen en la nube |

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/health` | Estado y versión desplegada |
| GET | `/tareas?pendientes=true` | Lista ordenada por fecha de entrega |
| POST | `/tareas` | Crea una tarea |
| GET | `/tareas/{id}` | Consulta una tarea |
| PATCH | `/tareas/{id}/completar` | Marca como completada |
| DELETE | `/tareas/{id}` | Elimina |

## Correr en local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check . && pytest
uvicorn app.main:app --reload      # http://localhost:8000/docs
```

Con Docker:

```bash
docker build -t tareas-api .
docker run -p 8000:8000 tareas-api
```

## Pipeline (`.github/workflows/ci-cd.yml`)

```
PR o push ─► 1. Lint ─► 2. Pruebas (3.11, 3.12) ─► 3. Build Docker + smoke test
                                                          │  (solo en push a main)
                                                          ▼
                                    4. Publicar en GHCR ─► 5. Deploy a Render + verificación
```

- **CI** (pasos 1–3) corre en cada pull request: si algo falla, el PR no se puede fusionar.
- **CD** (pasos 4–5) corre solo cuando el código llega a `main`. La imagen se etiqueta con el SHA del commit y el paso 5 espera a que `/health` reporte ese mismo SHA, así se comprueba que *esa* versión está en línea.

## Configuración (una sola vez)

1. Crear el repositorio en GitHub y subir este código a `main`.
2. Correr el pipeline una vez (pestaña **Actions**). El paso 5 fallará porque aún no hay servidor; es normal.
3. En GitHub → *Packages* → `tareas-api` → *Package settings*: cambiar visibilidad a **Public** (para que Render pueda descargar la imagen sin credenciales).
4. En Render: *New → Web Service → Deploy an existing image* → `ghcr.io/<usuario>/tareas-api:latest`. Plan *Free*.
5. En Render → *Settings*: copiar el **Deploy Hook**.
6. En GitHub → *Settings → Environments*: crear el entorno `produccion` y agregar:
   - Secreto `RENDER_DEPLOY_HOOK` = la URL del paso 5.
   - Variable `APP_URL` = la URL pública del servicio (ej. `https://tareas-api.onrender.com`).
7. (Opcional, recomendado) *Settings → Branches*: proteger `main` exigiendo que pasen los checks de CI antes de fusionar. En el entorno `produccion` se puede activar *Required reviewers* para tener una aprobación manual antes del deploy.

> Nota: en el plan gratuito, Render apaga el servicio tras unos minutos sin tráfico y la primera petición tarda ~1 min. Abre la URL antes de la demo.

## Guion de la demo en vivo (≈10 min)

1. **Mostrar la app en producción**: abrir la URL y `/health` → anotar la versión actual.
2. **Romper algo a propósito**: en una rama nueva cambiar `status_code=201` por `200` en `crear()`, abrir PR → el job *Pruebas* falla en rojo y el PR queda bloqueado.
3. **Arreglarlo**: revertir el cambio, push → todo en verde.
4. **Cambio visible**: en `inicio()` cambiar el título (ej. `📚 TareasAPI — Grupo 5`), fusionar el PR a `main`.
5. **Ver el CD**: en *Actions* seguir los pasos 4 y 5; al terminar, refrescar la página → nuevo título y nueva versión (SHA) en `/health`.
