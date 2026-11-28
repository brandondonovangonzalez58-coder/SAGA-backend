
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from app.models import Asistencia, Estudiante, GrupoMateria, Sesion


class AsistenciaController:

    @staticmethod
    def listar(db: Session, buscar: Optional[str] = None):
        query = db.query(Asistencia).options(
            joinedload(Asistencia.estudiante)
        )

        if buscar:
            try:
                id_b = int(buscar)
                query = query.filter(
                    (Asistencia.id_sesion == id_b) |
                    (Asistencia.id_estudiante == id_b)
                )
            except ValueError:
                query = query.filter(
                    Asistencia.estado.like(f"%{buscar}%")
                )

        return query.all()

    @staticmethod
    def obtener(id_asistencia: int, db: Session):
        asistencia = db.query(Asistencia).filter(
            Asistencia.id_asistencia == id_asistencia
        ).first()

        if not asistencia:
            raise HTTPException(
                status_code=404,
                detail="Asistencia no encontrada"
            )

        return asistencia

    @staticmethod
    def crear(datos, db: Session):
        try:
            nueva = Asistencia(**datos.model_dump())

            db.add(nueva)
            db.commit()
            db.refresh(nueva)

            return nueva

        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=400,
                detail="Ya existe asistencia para este alumno en esta sesión."
            )

    @staticmethod
    def actualizar(id_asistencia: int, datos, db: Session):
        asistencia = AsistenciaController.obtener(
            id_asistencia, db
        )

        try:
            for campo, valor in datos.model_dump(
                exclude_unset=True
            ).items():
                setattr(asistencia, campo, valor)

            db.commit()
            db.refresh(asistencia)

            return asistencia

        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=400,
                detail="Error al actualizar la asistencia."
            )

    @staticmethod
    def eliminar(id_asistencia: int, db: Session):
        asistencia = AsistenciaController.obtener(
            id_asistencia, db
        )

        try:
            db.delete(asistencia)
            db.commit()

            return {"mensaje": "Asistencia eliminada"}

        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=400,
                detail="No se puede eliminar la asistencia."
            )

    @staticmethod
    def registrar_desde_qr(
        id_grupo_materia: int,
        id_usuario: int,
        db: Session
    ):
        # 1. Buscar al estudiante por su usuario
        estudiante = db.query(Estudiante).filter(
            Estudiante.id_usuario == id_usuario
        ).first()

        if not estudiante:
            raise HTTPException(
                status_code=404,
                detail="El alumno no tiene un perfil registrado."
            )

        # 2. Buscar la asignación de la materia
        asignacion = db.query(GrupoMateria).filter(
            GrupoMateria.id_grupo_materia == id_grupo_materia
        ).first()

        if not asignacion:
            raise HTTPException(
                status_code=404,
                detail="La asignación de clase no existe."
            )

        # 3. Comprobar que el alumno pertenezca al grupo
        if estudiante.id_grupo != asignacion.id_grupo:
            raise HTTPException(
                status_code=403,
                detail="No perteneces a este grupo."
            )

        # 4. Buscar la última sesión ABIERTA de esa asignación
        sesion_activa = db.query(Sesion).filter(
            Sesion.id_grupo_materia == id_grupo_materia,
            Sesion.estado == "Abierta"
        ).order_by(
            Sesion.id_sesion.desc()
        ).first()

        if not sesion_activa:
            raise HTTPException(
                status_code=400,
                detail="No hay una sesión abierta para esta clase."
            )

        # 5. Comprobar si el alumno ya registró asistencia
        existente = db.query(Asistencia).filter(
            Asistencia.id_sesion == sesion_activa.id_sesion,
            Asistencia.id_estudiante == estudiante.id_estudiante
        ).first()

        if existente:
            raise HTTPException(
                status_code=400,
                detail="Ya registraste asistencia en esta clase."
            )

        # 6. Guardar asistencia
        try:
            nueva = Asistencia(
                id_sesion=sesion_activa.id_sesion,
                id_estudiante=estudiante.id_estudiante,
                estado="presente",
                registrado_por=id_usuario,
                fecha_registro=datetime.utcnow()
            )

            db.add(nueva)
            db.commit()
            db.refresh(nueva)

            return nueva

        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=400,
                detail="Ya existe asistencia para este alumno en esta sesión."
            )

        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=500,
                detail=f"Error al guardar la asistencia: {str(e)}"
            )
