from database import get_db
from fastapi import APIRouter, Depends, HTTPException
from schemas import CardCreate, CardResponse, CardUpdate
from services.card_service import CardService
from sqlalchemy.orm import Session
from ai.card_agent import card_agent
from ai.rag_obsidian import indexar_boveda

router = APIRouter(prefix="/cards", tags=["Cards"])
service = CardService()

@router.get("/", response_model=list[CardResponse], status_code=200)
def listar_tarjetas(estado: str | None = None, db: Session = Depends(get_db)):
    return service.get_cards(db, estado=estado)

@router.get("/{card_id}", response_model=CardResponse)
def tarjeta_por_id(card_id: int, db: Session = Depends(get_db)):
    card = service.get_card_by_id(db, card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Tarjeta no encontrada")
    return card

@router.post("/", response_model=CardResponse, status_code=201)
def crear_tarjeta(card_data: CardCreate, db: Session = Depends(get_db)):
    return service.create_card(db, card_data)

@router.patch("/{card_id}", response_model=CardResponse)
def actualizar_tarjeta(card_id: int, card_data: CardUpdate, db: Session = Depends(get_db)):
    card = service.update_card(db, card_id, card_data)
    if card is None:
        raise HTTPException(status_code=404, detail="Tarjeta no encontrada")
    return card

@router.delete("/{card_id}", status_code=204)
def eliminar_tarjeta(card_id: int, db: Session = Depends(get_db)):
    eliminado = service.delete_card(db, card_id)
    if not eliminado:
        raise HTTPException(status_code=404, detail="Tarjeta no encontrada")
    return None

@router.post("/{card_id}/analyze")
def analizar_tarjeta(card_id:int, db: Session= Depends(get_db)):
    card = service.get_card_by_id(db,card_id)
    if card is None:
        raise HTTPException(status_code=404,detail="Tarjeta no encontrada")
    resultado = card_agent.invoke({
        "titulo":card.titulo,
        "contenido": card.contenido,
        "prioridad": card.prioridad,
        "tags": card.tags,
        "resumen": card.resumen_ia,
        "obsidian_md":card.obsidian_md,
        "notas_relacionadas":[]
    })

    card.prioridad= resultado.get("prioridad",card.prioridad)
    card.tags= resultado.get("tags",card.tags)
    card.resumen_ia= resultado.get("resumen",card.resumen_ia)
    card.obsidian_md = resultado.get("obsidian_md",card.obsidian_md)

    db.commit()
    db.refresh(card)
    return {
        "card_id": card.id,
        "prioridad_sugerida": card.prioridad,
        "tags_sugeridos": card.tags,
        "resumen_ia": card.resumen_ia or "",
        "obsidian_md": card.obsidian_md or ""
    }
@router.post("/rag/index")
def reindexar_obsidian():
    chunks_indexados= indexar_boveda()
    return {"estado":"ok","chunks_indexados":chunks_indexados}

    
