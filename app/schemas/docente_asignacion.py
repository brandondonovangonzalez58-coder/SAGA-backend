from pydantic import BaseModel

# Para recibir los datos del frontend
class AsignacionCarreraSchema(BaseModel):
    id_docente: int
    id_carrera: int

class AsignacionGrupoSchema(BaseModel):
    id_docente: int
    id_grupo: int

# Para responder al frontend (opcional, pero buena práctica)
class MensajeRespuesta(BaseModel):
    mensaje: str