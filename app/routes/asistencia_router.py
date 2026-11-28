from fastapi import APIRouter, Depends, status, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from jose import jwt, JWTError

from app.database import get_db
from app.schemas import AsistenciaCreate, AsistenciaResponse
from app.controllers.asistencia_controller import AsistenciaController
# Importamos los modelos necesarios para la nueva ruta
from app.models import Estudiante, Sesion, GrupoMateria, Materia

router = APIRouter(prefix="/asistencias", tags=["Asistencias"])

SECRET_KEY = "saga_asistencias_token_secreto_2024"
ALGORITHM = "HS256"

@router.post("/qr/generar")
def generar_qr(datos: dict):
    id_asignacion = datos.get("id_asignacion")
    duracion = datos.get("duracion_minutos", 15)
    expiracion = datetime.utcnow() + timedelta(minutes=duracion)
    payload = {"id_asignacion": id_asignacion, "exp": expiracion}
    token_qr = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return {"token_qr": token_qr}

# RUTA OFICIAL DEL QR

@router.post("/qr/escanear")
async def escanear_qr(
    request: Request,
    db: Session = Depends(get_db)
):
    datos = await request.json()

    print("========== ESCANEO SAGA ==========")
    print("DATOS RECIBIDOS:", datos)

    token = datos.get("token_qr")
    id_usuario = datos.get("id_usuario")

    if not token or id_usuario is None:
        raise HTTPException(
            status_code=400,
            detail="Faltan datos (token_qr o id_usuario)"
        )

    try:
        id_usuario = int(id_usuario)

        # VALIDAR TOKEN
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        id_asignacion = payload.get("id_asignacion")

        if not id_asignacion:
            raise HTTPException(
                status_code=400,
                detail="El QR no contiene el ID de asignación."
            )

        print("ID USUARIO:", id_usuario)
        print("ID ASIGNACION:", id_asignacion)

        # REGISTRAR ASISTENCIA
        asistencia = AsistenciaController.registrar_desde_qr(
            int(id_asignacion),
            id_usuario,
            db
        )

        print("ASISTENCIA REGISTRADA:", asistencia.id_asistencia)

        return {
            "mensaje": "¡Asistencia registrada exitosamente!",
            "id_asistencia": asistencia.id_asistencia,
            "id_usuario": id_usuario,
            "id_asignacion": int(id_asignacion)
        }

    except JWTError:
        raise HTTPException(
            status_code=400,
            detail="El código QR ha expirado o es inválido."
        )

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()

        print("ERROR REGISTRANDO ASISTENCIA:", str(e))

        raise HTTPException(
            status_code=500,
            detail=f"Error al registrar asistencia: {str(e)}"
        )

# --- NUEVA RUTA: QRs ACTIVOS PARA EL ALUMNO ---
@router.get("/qr/activos-alumno/{id_usuario}")
def obtener_qr_activos_alumno(id_usuario: int, db: Session = Depends(get_db)):
    # 1. Buscamos al estudiante por su ID de usuario
    estudiante = db.query(Estudiante).filter(Estudiante.id_usuario == id_usuario).first()
    if not estudiante:
        raise HTTPException(status_code=404, detail="Alumno no encontrado")
    
    # 2. Buscamos las sesiones que estén "Abiertas" para el grupo del alumno
    sesiones_abiertas = db.query(Sesion).join(GrupoMateria).filter(
        GrupoMateria.id_grupo == estudiante.id_grupo,
        Sesion.estado == "Abierta"
    ).all()

    resultado = []
    for sesion in sesiones_abiertas:
        # 3. Generamos un token dinámico para esta sesión
        expiracion = datetime.utcnow() + timedelta(minutes=15)
        payload = {"id_asignacion": sesion.id_grupo_materia, "exp": expiracion}
        token_qr = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

        # 4. Buscamos el nombre de la materia
        gm = db.query(GrupoMateria).filter(GrupoMateria.id_grupo_materia == sesion.id_grupo_materia).first()
        materia = db.query(Materia).filter(Materia.id_materia == gm.id_materia).first() if gm else None

        resultado.append({
            "id_sesion": sesion.id_sesion,
            "materia": materia.nombre if materia else "Materia Desconocida",
            "tema": sesion.tema,
            "token_qr": token_qr
        })
    
    return resultado

# --- RUTAS CRUD NORMALES ---
# NOTA: Quitamos el response_model aquí para que el backend no falle al enviar datos extra a los reportes
@router.get("/")
def listar(buscar: Optional[str] = None, db: Session = Depends(get_db)):
    return AsistenciaController.listar(db, buscar)

@router.get("/{id_asistencia}", response_model=AsistenciaResponse)
def obtener(id_asistencia: int, db: Session = Depends(get_db)):
    return AsistenciaController.obtener(id_asistencia, db)

@router.post("/", response_model=AsistenciaResponse, status_code=status.HTTP_201_CREATED)
def crear(datos: AsistenciaCreate, db: Session = Depends(get_db)):
    return AsistenciaController.crear(datos, db)

@router.put("/{id_asistencia}", response_model=AsistenciaResponse)
def actualizar(id_asistencia: int, datos: AsistenciaCreate, db: Session = Depends(get_db)):
    return AsistenciaController.actualizar(id_asistencia, datos, db)

@router.delete("/{id_asistencia}")
def eliminar(id_asistencia: int, db: Session = Depends(get_db)):
    return AsistenciaController.eliminar(id_asistencia, db)