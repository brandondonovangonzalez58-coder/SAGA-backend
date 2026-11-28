from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from typing import Optional
from app.models import Docente, Usuario
from app.utils.security import hash_password # Asegúrate de tener esto

class DocenteController:

    @staticmethod
    def _formatear_docente(doc: Docente):
        return {
            "id_docente": doc.id_docente,
            "id_usuario": doc.id_usuario,
            "numero_empleado": doc.numero_empleado,
            "especialidad": doc.especialidad,
            # Datos planos para la tabla del front
            "nombre": doc.usuario.nombre if doc.usuario else "Sin nombre",
            "apellidos": doc.usuario.apellidos if doc.usuario else "",
            "correo": doc.usuario.correo if doc.usuario else "",
            "usuario": {
                "id_usuario": doc.usuario.id_usuario,
                "nombre": doc.usuario.nombre,
                "apellidos": doc.usuario.apellidos,
                "correo": doc.usuario.correo,
                "id_rol": doc.usuario.id_rol,
                "rol": doc.usuario.rol.nombre if doc.usuario.rol else None,
                "activo": doc.usuario.activo
            } if doc.usuario else None
        }

    @staticmethod
    def listar(db: Session, buscar: Optional[str] = None):
        query = db.query(Docente).options(
            joinedload(Docente.usuario).joinedload(Usuario.rol)
        )
        if buscar:
            query = query.join(Docente.usuario).filter(
                (Docente.numero_empleado.like(f"%{buscar}%")) | 
                (Docente.especialidad.like(f"%{buscar}%")) |
                (Usuario.nombre.like(f"%{buscar}%")) |
                (Usuario.apellidos.like(f"%{buscar}%"))
            )
        return [DocenteController._formatear_docente(doc) for doc in query.all()]

    @staticmethod
    def obtener(id_docente: int, db: Session):
        doc = db.query(Docente).options(
            joinedload(Docente.usuario).joinedload(Usuario.rol)
        ).filter(Docente.id_docente == id_docente).first()
        
        if not doc:
            raise HTTPException(status_code=404, detail="Docente no encontrado")
        return DocenteController._formatear_docente(doc)

    @staticmethod
    def crear(datos, db: Session):
        try:
            # 1. Verificar si el correo ya existe
            existe = db.query(Usuario).filter(Usuario.correo == datos.correo).first()
            if existe:
                raise HTTPException(status_code=400, detail="El correo ya está registrado.")

            # 2. Crear el Usuario (Rol 2 = Docente)
            nuevo_usuario = Usuario(
                nombre=datos.nombre,
                apellidos=datos.apellidos,
                correo=datos.correo,
                password_hash=hash_password(datos.password),
                id_rol=2, # Rol de Docente
                activo=True
            )
            db.add(nuevo_usuario)
            db.commit()
            db.refresh(nuevo_usuario)

            # 3. Crear el Docente vinculado al nuevo usuario
            nuevo_docente = Docente(
                id_usuario=nuevo_usuario.id_usuario,
                numero_empleado=datos.numero_empleado,
                especialidad=datos.especialidad
            )
            db.add(nuevo_docente)
            db.commit()
            db.refresh(nuevo_docente)

            return DocenteController.obtener(nuevo_docente.id_docente, db)

        except IntegrityError as e:
            db.rollback()
            print("Error de integridad:", e)
            raise HTTPException(status_code=400, detail="El número de empleado ya existe.")
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")

    @staticmethod
    def actualizar(id_docente: int, datos, db: Session):
        doc = db.query(Docente).filter(Docente.id_docente == id_docente).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Docente no encontrado")
        try:
            # Actualizar datos del docente
            doc.numero_empleado = datos.numero_empleado
            doc.especialidad = datos.especialidad
            
            # Actualizar datos del usuario
            if doc.usuario:
                doc.usuario.nombre = datos.nombre
                doc.usuario.apellidos = datos.apellidos
                doc.usuario.correo = datos.correo
                if datos.password:
                    doc.usuario.password_hash = hash_password(datos.password)

            db.commit()
            db.refresh(doc)
            return DocenteController.obtener(id_docente, db)
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Datos duplicados o inválidos.")

    @staticmethod
    def eliminar(id_docente: int, db: Session):
        doc = db.query(Docente).filter(Docente.id_docente == id_docente).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Docente no encontrado")
        try:
            # Eliminamos el docente y opcionalmente el usuario si quieres
            db.delete(doc)
            db.commit()
            return {"mensaje": "Docente eliminado correctamente"}
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="No se puede eliminar: El docente tiene materias asignadas.")