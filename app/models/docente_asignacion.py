from sqlalchemy import Column, Integer, ForeignKey
# IMPORTANTE: Importa "Base" desde donde tengas tu configuración de base de datos
from app.database import Base  # <-- Asegúrate de que esta línea no tenga el '#' adelante

class DocenteCarrera(Base):
    __tablename__ = "docente_carreras"

    id_docente_carrera = Column(Integer, primary_key=True, index=True)
    id_usuario_docente = Column(Integer, ForeignKey("usuarios.id_usuario"))
    id_carrera = Column(Integer, ForeignKey("carreras.id_carrera"))

class DocenteGrupo(Base):
    __tablename__ = "docente_grupos"

    id_docente_grupo = Column(Integer, primary_key=True, index=True)
    id_usuario_docente = Column(Integer, ForeignKey("usuarios.id_usuario"))
    id_grupo = Column(Integer, ForeignKey("grupos.id_grupo"))