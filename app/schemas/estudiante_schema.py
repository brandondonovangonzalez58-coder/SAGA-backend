from pydantic import BaseModel
from typing import Optional
from datetime import date

class EstudianteCreate(BaseModel):
    # Datos del Usuario
    nombre: str
    apellidos: str
    correo: str
    password: str
    matricula: Optional[str] = None
    id_rol: int = 3  # 3 = Estudiante por defecto
    
    # Datos del Estudiante
    id_grupo: int
    fecha_ingreso: Optional[date] = None

class EstudianteResponse(BaseModel):
    id_estudiante: int
    id_usuario: int
    id_grupo: int
    fecha_ingreso: Optional[date]
    nombre: str
    apellidos: str
    correo: str
    matricula: Optional[str]
    nombre_grupo: Optional[str]

    class Config:
        from_attributes = True