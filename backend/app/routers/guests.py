from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Guest
from app.schemas.schemas import GuestOut, GuestCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[GuestOut])
def list_guests(q: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    query = db.query(Guest)
    if q:
        query = query.filter((Guest.name.contains(q)) | (Guest.phone.contains(q)) | (Guest.id_card.contains(q)))
    return query.order_by(Guest.created_at.desc()).all()

@router.post("", response_model=GuestOut)
def create_guest(data: GuestCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    g = Guest(**data.dict())
    db.add(g); db.commit(); db.refresh(g); return g

@router.put("/{gid}", response_model=GuestOut)
def update_guest(gid: int, data: GuestCreate, db: Session = Depends(get_db), _=require_role("admin", "manager", "receptionist")):
    g = db.query(Guest).filter(Guest.id == gid).first()
    if not g: raise HTTPException(status_code=404, detail="客户不存在")
    for k, v in data.dict().items(): setattr(g, k, v)
    db.commit(); db.refresh(g); return g

@router.delete("/{gid}")
def delete_guest(gid: int, db: Session = Depends(get_db), _=require_role("admin")):
    g = db.query(Guest).filter(Guest.id == gid).first()
    if not g: raise HTTPException(status_code=404, detail="客户不存在")
    db.delete(g); db.commit()
    return {"message": "客户已删除"}
