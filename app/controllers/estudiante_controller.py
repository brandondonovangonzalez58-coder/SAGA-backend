from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from typing import Optional
from app.models import Estudiante, Usuario
from app.utils.security import hash_password

class EstudianteController:

    @staticmethod
    def _formatear_estudiante(est: Estudiante):
        return {
            "id_estudiante": est.id_estudiante,
            "id_usuario": est.id_usuario,
            "id_grupo": est.id_grupo,
            "fecha_ingreso": est.fecha_ingreso,
            "grupo": {
                "id_grupo": est.grupo.id_grupo,
                "nombre": est.grupo.nombre,
                "turno": est.grupo.turno
            } if est.grupo else None,
            "usuario": {
                "id_usuario": est.usuario.id_usuario,
                "nombre": est.usuario.nombre,
                "apellidos": est.usuario.apellidos,
                "correo": est.usuario.correo,
                "matricula": est.usuario.matricula,
                "id_rol": est.usuario.id_rol,
                "rol": est.usuario.rol.nombre if est.usuario.rol else None,
                "activo": est.usuario.activo
            } if est.usuario else None,
            # Datos planos para la tabla del Frontend
            "nombre": est.usuario.nombre if est.usuario else "Sin nombre",
            "apellidos": est.usuario.apellidos if est.usuario else "",
            "correo": est.usuario.correo if est.usuario else "",
            "matricula": est.usuario.matricula if est.usuario else "",
            "nombre_grupo": est.grupo.nombre if est.grupo else "Sin grupo"
        }

    @staticmethod
    def listar(db: Session, buscar: Optional[str] = None):
        query = db.query(Estudiante).options(
            joinedload(Estudiante.usuario).joinedload(Usuario.rol),
            joinedload(Estudiante.grupo)
        )
        if buscar:
            query = query.join(Estudiante.usuario).filter(
                (Usuario.nombre.like(f"%{buscar}%")) | 
                (Usuario.apellidos.like(f"%{buscar}%")) |
                (Usuario.matricula.like(f"%{buscar}%"))
            )
        estudiantes = query.all()
        return [EstudianteController._formatear_estudiante(est) for est in estudiantes]

    @staticmethod
    def listar_por_grupo(id_grupo: int, db: Session):
        estudiantes = db.query(Estudiante).options(
            joinedload(Estudiante.usuario).joinedload(Usuario.rol),
            joinedload(Estudiante.grupo)
        ).filter(Estudiante.id_grupo == id_grupo).all()
        return [EstudianteController._formatear_estudiante(est) for est in estudiantes]

    # 🚨 ESTE ERA EL MÉTODO QUE FALTABA 🚨
    @staticmethod
    def obtener(id_estudiante: int, db: Session):
        est = db.query(Estudiante).options(
            joinedload(Estudiante.usuario).joinedload(Usuario.rol),
            joinedload(Estudiante.grupo)
        ).filter(Estudiante.id_estudiante == id_estudiante).first()
        
        if not est:
            raise HTTPException(status_code=404, detail="Estudiante no encontrado")
        return EstudianteController._formatear_estudiante(est)

    @staticmethod
    def crear(datos, db: Session):
        try:
            # Verificar si el correo ya existe
            existe = db.query(Usuario).filter(Usuario.correo == datos.correo).first()
            if existe:
                raise HTTPException(status_code=400, detail="El correo ya está registrado.")

            # Crear el Usuario
            nuevo_usuario = Usuario(
                nombre=datos.nombre,
                apellidos=datos.apellidos,
                correo=datos.correo,
                password_hash=hash_password(datos.password),
                matricula=datos.matricula,
                id_rol=datos.id_rol,
                activo=True
            )
            db.add(nuevo_usuario)
            db.commit()
            db.refresh(nuevo_usuario)

            # Crear el Estudiante
            nuevo_estudiante = Estudiante(
                id_usuario=nuevo_usuario.id_usuario,
                id_grupo=datos.id_grupo,
                fecha_ingreso=datos.fecha_ingreso
            )
            db.add(nuevo_estudiante)
            db.commit()
            db.refresh(nuevo_estudiante)

            return EstudianteController.obtener(nuevo_estudiante.id_estudiante, db)

        except IntegrityError as e:
            db.rollback()
            print("Error de integridad:", e)
            raise HTTPException(status_code=400, detail="El ID de grupo no existe o el alumno ya está registrado.")
        except Exception as e:
            db.rollback()
            print("Error inesperado:", e)
            raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")

    @staticmethod
    def actualizar(id_estudiante: int, datos, db: Session):
        est_db = db.query(Estudiante).filter(Estudiante.id_estudiante == id_estudiante).first()
        if not est_db:
             raise HTTPException(status_code=404, detail="Estudiante no encontrado")
        try:
            # Actualizar datos del estudiante
            if datos.id_grupo:
                est_db.id_grupo = datos.id_grupo
            if datos.fecha_ingreso is not None:
                est_db.fecha_ingreso = datos.fecha_ingreso
                
            # Actualizar datos del usuario asociado
            if est_db.usuario:
                if datos.nombre: est_db.usuario.nombre = datos.nombre
                if datos.apellidos: est_db.usuario.apellidos = datos.apellidos
                if datos.correo: est_db.usuario.correo = datos.correo
                if datos.matricula: est_db.usuario.matricula = datos.matricula

            db.commit()
            db.refresh(est_db)
            return EstudianteController.obtener(id_estudiante, db)
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="No se pudo actualizar: Revisa que los IDs existan.")

    @staticmethod
    def eliminar(id_estudiante: int, db: Session):
        est = db.query(Estudiante).filter(Estudiante.id_estudiante == id_estudiante).first()
        if not est:
            raise HTTPException(status_code=404, detail="Estudiante no encontrado")
        try:
            db.delete(est)
            db.commit()
            return {"mensaje": "Estudiante eliminado correctamente"}
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="No se puede eliminar: El estudiante tiene asistencias ligadas.")