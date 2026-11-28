from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.usuario import Usuario
from app.models.carrera import Carrera
from app.models.grupo import Grupo
from app.models.docente_asignacion import DocenteCarrera, DocenteGrupo
from app.models.docente import Docente # <-- IMPORTANTE
from app.schemas.docente_asignacion import (
    AsignacionCarreraSchema,
    AsignacionGrupoSchema,
    MensajeRespuesta
)

router = APIRouter(prefix="/asignaciones", tags=["Asignaciones"])

@router.post("/carrera", response_model=MensajeRespuesta)
def asignar_carrera(datos: AsignacionCarreraSchema, db: Session = Depends(get_db)):
    # 1. Verificar si el docente existe por su ID de usuario
    docente = db.query(Docente).filter(Docente.id_usuario == datos.id_docente).first()
    if not docente:
        raise HTTPException(status_code=404, detail="Docente no encontrado")
    
    # 2. Verificar si ya existe la asignación
    existe = db.query(DocenteCarrera).filter_by(
        id_usuario_docente=datos.id_docente, 
        id_carrera=datos.id_carrera
    ).first()
    
    if existe:
        raise HTTPException(status_code=400, detail="Esta carrera ya está asignada al docente")
    
    nueva = DocenteCarrera(
        id_usuario_docente=datos.id_docente, 
        id_carrera=datos.id_carrera
    )
    db.add(nueva)
    db.commit()
    return {"mensaje": "Carrera asignada correctamente"}

@router.post("/grupo", response_model=MensajeRespuesta)
def asignar_grupo(datos: AsignacionGrupoSchema, db: Session = Depends(get_db)):
    # 1. Verificar si el docente existe por su ID de usuario
    docente = db.query(Docente).filter(Docente.id_usuario == datos.id_docente).first()
    if not docente:
        raise HTTPException(status_code=404, detail="Docente no encontrado")
        
    existe = db.query(DocenteGrupo).filter_by(
        id_usuario_docente=datos.id_docente, 
        id_grupo=datos.id_grupo
    ).first()
    
    if existe:
        raise HTTPException(status_code=400, detail="Este grupo ya está asignado al docente")
    
    nuevo = DocenteGrupo(
        id_usuario_docente=datos.id_docente, 
        id_grupo=datos.id_grupo
    )
    db.add(nuevo)
    db.commit()
    return {"mensaje": "Grupo asignado correctamente"}

@router.get("/docente/{id_docente}")
def obtener_asignaciones_docente(id_docente: int, db: Session = Depends(get_db)):
    carreras = db.query(Carrera).join(
        DocenteCarrera, Carrera.id_carrera == DocenteCarrera.id_carrera
    ).filter(DocenteCarrera.id_usuario_docente == id_docente).all()
    
    grupos = db.query(Grupo).join(
        DocenteGrupo, Grupo.id_grupo == DocenteGrupo.id_grupo
    ).filter(DocenteGrupo.id_usuario_docente == id_docente).all()
    
    return {"carreras": carreras, "grupos": grupos}