from sqlalchemy import Column,Float,Integer,String,DateTime
from database import Base
from datetime import datetime

class CardDB(Base):
    __tablename__ = "cards"
    id = Column(Integer,primary_key= True, index=True)
    titulo = Column(String,nullable=False)
    contenido= Column(String,nullable=False)
    estado= Column(String, default="inbox") # Inbox, todo, doing
    prioridad= Column(String,default="media") # baja, media, alta
    tags= Column(String, default="")
    resumen_ia = Column(String, nullable=True) # True por si habia alguna de antes que no de eerror
    obsidian_md = Column(String, nullable=True)
    creado_en= Column(DateTime, default=datetime.utcnow)