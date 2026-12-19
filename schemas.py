from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime


class CardCreate(BaseModel):
    titulo: str = Field(min_length=3)
    contenido: str = Field(min_length=5)
    prioridad: str = Field(default="media")
    tags: str = Field(default="")
class CardUpdate(BaseModel):
    titulo: str | None = None
    contenido: str | None = None
    estado: str | None = None
    prioridad: str | None = None
    tags: str | None = None
class CardResponse(BaseModel):
    id: int
    titulo: str
    contenido: str
    estado: str
    prioridad: str
    tags: str
    resumen_ia: str | None = None
    obsidian_md: str | None= None
    creado_en: datetime
    model_config = ConfigDict(from_attributes=True)
