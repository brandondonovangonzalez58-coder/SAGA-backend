from pydantic import BaseModel, Field
from typing import Optional
from app.schemas.usuario_schema import UsuarioResponse

class DocenteCreate(BaseModel):
    # Datos del Usuario
    nombre: str = Field(..., description="Nombre del docente")
    apellidos: str = Field(..., description="Apellidos del docente")
    correo: str = Field(..., description="Correo electrónico")
    password: str = Field(..., description="Contraseña de acceso")
    
    # Datos del Docente
    numero_empleado: str = Field(..., description="Número de empleado único")
    especialidad: Optional[str] = Field(None, description="Especialidad del docente")

class DocenteResponse(BaseModel):
    id_docente: int
    id_usuario: int
    numero_empleado: str
    especialidad: Optional[str]
    
    # Datos planos para el Frontend
    nombre: str
    apellidos: str
    correo: str
    
    # Objeto anidado (opcional, por si lo necesitas)
    usuario: Optional[UsuarioResponse] = None

    class Config:
        from_attributes = True