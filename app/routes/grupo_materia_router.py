from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.schemas import GrupoMateriaCreate, GrupoMateriaResponse
from app.controllers.grupo_materia_controller import GrupoMateriaController
from app.models.grupo import Grupo
from app.models.materia import Materia
from app.models.carrera import Carrera
from app.models.usuario import Usuario
from app.models.docente import Docente  # <-- Importamos la tabla de docentes

router = APIRouter(prefix="/grupo-materias", tags=["GrupoMaterias"])

@router.get("/", response_model=List[GrupoMateriaResponse], summary="Listar asignaciones")
def listar(buscar: Optional[str] = None, db: Session = Depends(get_db)):
    return GrupoMateriaController.listar(db, buscar)

@router.get("/detalladas")
def obtener_asignaciones_detalladas(db: Session = Depends(get_db)):
    try:
        asignaciones = GrupoMateriaController.listar(db, None)
        todos_los_grupos = db.query(Grupo).all()
        todas_las_materias = db.query(Materia).all()
        todas_las_carreras = db.query(Carrera).all()
        
        # Traemos los docentes y los usuarios
        todos_los_docentes = db.query(Docente).all()
        todos_los_usuarios = db.query(Usuario).all()
        
        resultado = []
        for asignacion in asignaciones:
            grupo = next((g for g in todos_los_grupos if g.id_grupo == asignacion.id_grupo), None)
            materia = next((m for m in todas_las_materias if m.id_materia == asignacion.id_materia), None)
            
            carrera = None
            docente_nombre = "Sin docente asignado"
            id_docente_asignado = getattr(asignacion, 'id_docente', None)
            
            if grupo:
                carrera = next((c for c in todas_las_carreras if c.id_carrera == grupo.id_carrera), None)
                
                if id_docente_asignado:
                    # Buscamos el docente por su id_docente
                    docente = next((d for d in todos_los_docentes if d.id_docente == id_docente_asignado), None)
                    if docente:
                        # Buscamos el nombre en la tabla de usuarios usando el id_usuario del docente
                        usuario = next((u for u in todos_los_usuarios if u.id_usuario == docente.id_usuario), None)
                        if usuario:
                            nombre = getattr(usuario, 'nombre', "") or ""
                            apellido = getattr(usuario, 'apellido_paterno', "") or ""
                            docente_nombre = f"{nombre} {apellido}".strip()
                        else:
                            docente_nombre = "Docente sin usuario"

            resultado.append({
                "id_grupo_materia": asignacion.id_grupo_materia,
                "id_grupo": asignacion.id_grupo,
                "nombre_grupo": grupo.nombre if grupo else "Grupo Desconocido",
                "id_materia": asignacion.id_materia,
                "nombre_materia": materia.nombre if materia else "Materia Desconocida",
                "id_carrera": grupo.id_carrera if grupo else None,
                "nombre_carrera": carrera.nombre if carrera else "Carrera Desconocida",
                "id_docente": id_docente_asignado,
                "nombre_docente": docente_nombre
            })
            
        return resultado
        
    except Exception as e:
        print(f"🔥 ERROR EN DETALLADAS: {e}") 
        raise e

@router.get("/{id_gm}", response_model=GrupoMateriaResponse, summary="Obtener asignación")
def obtener(id_gm: int, db: Session = Depends(get_db)):
    return GrupoMateriaController.obtener(id_gm, db)

@router.post("/", response_model=GrupoMateriaResponse, status_code=status.HTTP_201_CREATED, summary="Crear asignación")
def crear(datos: GrupoMateriaCreate, db: Session = Depends(get_db)):
    return GrupoMateriaController.crear(datos, db)

@router.put("/{id_gm}", response_model=GrupoMateriaResponse, summary="Actualizar asignación")
def actualizar(id_gm: int, datos: GrupoMateriaCreate, db: Session = Depends(get_db)):
    return GrupoMateriaController.actualizar(id_gm, datos, db)

@router.delete("/{id_gm}", summary="Eliminar asignación")
def eliminar(id_gm: int, db: Session = Depends(get_db)):
    return GrupoMateriaController.eliminar(id_gm, db)