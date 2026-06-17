from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.models import Payment, CheckIn
from app.schemas.schemas import PaymentOut, PaymentCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[PaymentOut])
def list_payments(check_in_id: int = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(Payment).order_by(Payment.pay_time.desc())
    if check_in_id: q = q.filter(Payment.check_in_id == check_in_id)
    return q.all()

@router.post("", response_model=PaymentOut)
def create_payment(data: PaymentCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    ci = db.query(CheckIn).filter(CheckIn.id == data.check_in_id).first()
    if not ci: raise HTTPException(status_code=400, detail="入住单不存在")
    p = Payment(**data.dict())
    db.add(p); db.commit(); db.refresh(p); return p
