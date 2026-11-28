from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.usuario import Usuario
from app.models.carrera import Carrera
from app.models.grupo import Grupo
from app.models.docente_asignacion import DocenteCarrera, DocenteGrupo

class AsignacionController:

    @staticmethod
    def asignar_carrera(db: Session, id_docente: int, id_carrera: int):
        # Verificamos si el docente existe y es un docente real
        docente = db.query(Usuario).filter(Usuario.id_usuario == id_docente, Usuario.id_rol == 2).first()
        if not docente:
            raise HTTPException(status_code=404, detail="Docente no encontrado")

        # Verificamos si ya está asignado
        existe = db.query(DocenteCarrera).filter_by(id_usuario_docente=id_docente, id_carrera=id_carrera).first()
        if existe:
            raise HTTPException(status_code=400, detail="La carrera ya está asignada a este docente")

        nueva = DocenteCarrera(id_usuario_docente=id_docente, id_carrera=id_carrera)
        db.add(nueva)
        db.commit()
        return {"mensaje": "Carrera asignada exitosamente"}

    @staticmethod
    def asignar_grupo(db: Session, id_docente: int, id_grupo: int):
        # Verificamos que el grupo exista
        grupo = db.query(Grupo).filter(Grupo.id_grupo == id_grupo).first()
        if not grupo:
            raise HTTPException(status_code=404, detail="Grupo no encontrado")

        existe = db.query(DocenteGrupo).filter_by(id_usuario_docente=id_docente, id_grupo=id_grupo).first()
        if existe:
            raise HTTPException(status_code=400, detail="El grupo ya está asignado a este docente")

        nuevo = DocenteGrupo(id_usuario_docente=id_docente, id_grupo=id_grupo)
        db.add(nuevo)
        db.commit()
        return {"mensaje": "Grupo asignado exitosamente"}

    @staticmethod
    def obtener_asignaciones(db: Session, id_docente: int):
        carreras = db.query(Carrera).join(
            DocenteCarrera, Carrera.id_carrera == DocenteCarrera.id_carrera
        ).filter(DocenteCarrera.id_usuario_docente == id_docente).all()
        
        grupos = db.query(Grupo).join(
            DocenteGrupo, Grupo.id_grupo == DocenteGrupo.id_grupo
        ).filter(DocenteGrupo.id_usuario_docente == id_docente).all()
        
        return {"carreras": carreras, "grupos": grupos}