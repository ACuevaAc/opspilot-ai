from fastapi import FastAPI
from routers import cards
import models
from database import engine

models.Base.metadata.create_all(engine)

app = FastAPI(title="Gestion de Tarjetas")

app.include_router(cards.router)

@app.get("/")
def health_check():
    return {"estado":"online"}