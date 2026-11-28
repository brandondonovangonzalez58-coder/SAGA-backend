from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
from app.models import Rol

class RolController:

    @staticmethod
    def listar(db: Session, buscar: Optional[str] = None):
        query = db.query(Rol)
        if buscar:
            query = query.filter(Rol.nombre.like(f"%{buscar}%"))
        return query.all()

    @staticmethod
    def obtener(id_rol: int, db: Session):
        rol = db.query(Rol).filter(Rol.id_rol == id_rol).first()
        if not rol:
            raise HTTPException(status_code=404, detail="Rol no encontrado")
        return rol

    @staticmethod
    def crear(datos, db: Session):
        try:
            nuevo = Rol(**datos.model_dump())
            db.add(nuevo)
            db.commit()
            db.refresh(nuevo)
            return nuevo
        except Exception:
            db.rollback()
            raise HTTPException(status_code=400, detail="El nombre del rol ya existe.")

    @staticmethod
    def actualizar(id_rol: int, datos, db: Session):
        rol = RolController.obtener(id_rol, db)
        try:
            for campo, valor in datos.model_dump(exclude_unset=True).items():
                setattr(rol, campo, valor)
            db.commit()
            db.refresh(rol)
            return rol
        except Exception:
            db.rollback()
            raise HTTPException(status_code=400, detail="El nombre del rol ya está en uso.")

    @staticmethod
    def eliminar(id_rol: int, db: Session):
        rol = RolController.obtener(id_rol, db)
        try:
            db.delete(rol)
            db.commit()
            return {"mensaje": "Rol eliminado"}
        except Exception:
            db.rollback()
            raise HTTPException(status_code=400, detail="No se puede eliminar: tiene usuarios asignados.")