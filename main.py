
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.routes import (
    auth_router,
    rol_router,
    carrera_router,
    grupo_router,
    estudiante_router,
    materia_router,
    grupo_materia_router,
    sesion_router,
    asistencia_router,
    periodo_router,
    usuario_router,
    docente_router,
    asignacion_router,
)

# ============================================================
# INFORMACIÓN DE LA API
# ============================================================

description = """
SAGA API es el backend del **Sistema de Administración y Gestión Académica**.

## Módulos

* **Autenticación** — login y tokens JWT.
* **Usuarios** — gestión de cuentas de acceso.
* **Docentes** — gestión del personal docente.
* **Asignaciones** — asignación de carreras y grupos a docentes.
* **Roles** — catálogo de roles.
* **Carreras** — catálogo de carreras.
* **Grupos** — grupos por carrera.
* **Estudiantes** — alumnos inscritos.
* **Materias** — catálogo de materias.
* **GrupoMaterias** — asignación de materias a grupos.
* **Sesiones** — clases impartidas.
* **Asistencias** — registro de asistencia.
* **Periodos** — periodos académicos.
"""

# ============================================================
# ETIQUETAS DE SWAGGER
# ============================================================

tags_metadata = [
    {"name": "Autenticación", "description": "Login y tokens JWT."},
    {"name": "Usuarios", "description": "Gestión de cuentas de acceso."},
    {"name": "Docentes", "description": "Gestión del personal docente."},
    {"name": "Asignaciones", "description": "Asignar carreras y grupos a docentes."},
    {"name": "Roles", "description": "Catálogo de roles."},
    {"name": "Carreras", "description": "Catálogo de carreras."},
    {"name": "Grupos", "description": "Grupos por carrera."},
    {"name": "Estudiantes", "description": "Alumnos inscritos."},
    {"name": "Materias", "description": "Catálogo de materias."},
    {"name": "GrupoMaterias", "description": "Asignación de materias a grupos."},
    {"name": "Sesiones", "description": "Clases impartidas."},
    {"name": "Asistencias", "description": "Registro de asistencia."},
    {"name": "Periodos", "description": "Periodos académicos."},
    {"name": "Root", "description": "Endpoint raíz."},
]

# ============================================================
# CREACIÓN DE LA APLICACIÓN FASTAPI
# ============================================================

app = FastAPI(
    title="SAGA API",
    description=description,
    summary="API para el Sistema de Administración y Gestión Académica.",
    version="1.0.0",

    docs_url="/api-docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",

    contact={
        "name": "Brandon Donovan González Florencio",
        "email": "brandon@saga.com",
    },

    license_info={
        "name": "Uso académico",
    },

    openapi_tags=tags_metadata,
)

# ============================================================
# CONFIGURACIÓN CORS
# ============================================================

# Direcciones permitidas para desarrollo local.
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",

    "http://localhost:8080",
    "http://127.0.0.1:8080",

    "http://localhost:8081",
    "http://127.0.0.1:8081",

    "http://192.168.100.3:8081",
]

# Dirección del frontend publicado.
# Se configura desde las variables de entorno de Render.
frontend_url = os.getenv("FRONTEND_URL", "").strip().rstrip("/")

if frontend_url:
    allowed_origins.append(frontend_url)

# Elimina duplicados y valores vacíos.
allowed_origins = list(dict.fromkeys(
    origin for origin in allowed_origins if origin
))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# REGISTRO DE RUTAS
# ============================================================

app.include_router(auth_router)
app.include_router(usuario_router)
app.include_router(docente_router)
app.include_router(asignacion_router)

app.include_router(rol_router)
app.include_router(carrera_router)
app.include_router(grupo_router)
app.include_router(estudiante_router)
app.include_router(materia_router)
app.include_router(grupo_materia_router)
app.include_router(sesion_router)
app.include_router(asistencia_router)
app.include_router(periodo_router)

# ============================================================
# ENDPOINT PRINCIPAL
# ============================================================

@app.get(
    "/",
    tags=["Root"],
    summary="Verificar estado de la API",
)
def raiz():
    return {
        "mensaje": "SAGA API funcionando correctamente",
        "estado": "activo",
        "documentacion": "/api-docs",
        "version": "1.0.0",
    }

# ============================================================
# EJECUCIÓN LOCAL
# ============================================================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=True,
    )
