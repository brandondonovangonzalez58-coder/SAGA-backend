from sqlalchemy import Column, String, Integer, DateTime, Boolean
from datetime import datetime
from app.database import Base

class SesionQR(Base):
    __tablename__ = "sesiones_qr"

    id_sesion = Column(String, primary_key=True, index=True)
    id_grupo = Column(Integer) # Para saber a qué grupo pertenece
    id_administrador = Column(Integer) # Quién lo generó
    activa = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    fecha_expiracion = Column(DateTime)