from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from decimal import Decimal
from app.core.database import get_db
from app.models.models import Charge, CheckIn
from app.schemas.schemas import ChargeOut, ChargeCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[ChargeOut])
def list_charges(check_in_id: int = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(Charge).order_by(Charge.charge_time.desc())
    if check_in_id: q = q.filter(Charge.check_in_id == check_in_id)
    return q.all()

@router.post("", response_model=ChargeOut)
def create_charge(data: ChargeCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    ci = db.query(CheckIn).filter(CheckIn.id == data.check_in_id).first()
    if not ci: raise HTTPException(status_code=400, detail="入住单不存在")
    amount = Decimal(data.quantity) * data.unit_price
    c = Charge(**data.dict(), amount=amount)
    db.add(c); db.commit(); db.refresh(c); return c
