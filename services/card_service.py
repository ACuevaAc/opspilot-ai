from models import CardDB
from schemas import CardCreate,CardUpdate
from sqlalchemy.orm import Session

class CardService:
    def get_cards(self,db: Session, estado:str| None=None) -> list[CardDB]:
        if(estado is not None):
            return db.query(CardDB).filter(CardDB.estado== estado).all()
        else:
            return db.query(CardDB).all()
    def create_card(self,db:Session,card_data: CardCreate) -> CardDB:
        nueva_tarjeta= CardDB(**card_data.model_dump(exclude={"estado"}),estado="inbox")
        db.add(nueva_tarjeta)
        db.commit()
        db.refresh(nueva_tarjeta)
        return nueva_tarjeta
    def get_card_by_id(self,db:Session,card_id:int) -> CardDB |None:
        return db.query(CardDB).filter(CardDB.id==card_id).first() 
    def update_card(self,db:Session,card_id:int,card_data: CardUpdate) -> CardDB | None:
        card = self.get_card_by_id(db,card_id)
        if card is None:
            return None

        update_data= card_data.model_dump(exclude_unset= True)
        for key,value in update_data.items():
            setattr(card,key,value)
        db.commit()
        db.refresh(card)
        return card
    def delete_card(self,db: Session, card_id: int) -> bool:
        card = self.get_card_by_id(db,card_id)
        if card is None:
            return False
        db.delete(card)
        db.commit()
        return True
        