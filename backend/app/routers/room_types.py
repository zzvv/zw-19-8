from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.models import RoomType
from app.schemas.schemas import RoomTypeOut, RoomTypeCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

@router.get("", response_model=List[RoomTypeOut])
def list_room_types(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(RoomType).filter(RoomType.is_active == True).all()

@router.post("", response_model=RoomTypeOut)
def create_room_type(data: RoomTypeCreate, db: Session = Depends(get_db), _=require_role("admin", "manager")):
    rt = RoomType(**data.dict())
    db.add(rt); db.commit(); db.refresh(rt)
    return rt

@router.put("/{tid}", response_model=RoomTypeOut)
def update_room_type(tid: int, data: RoomTypeCreate, db: Session = Depends(get_db), _=require_role("admin", "manager")):
    rt = db.query(RoomType).filter(RoomType.id == tid).first()
    if not rt: raise HTTPException(status_code=404, detail="房型不存在")
    for k, v in data.dict().items(): setattr(rt, k, v)
    db.commit(); db.refresh(rt); return rt

@router.delete("/{tid}")
def delete_room_type(tid: int, db: Session = Depends(get_db), _=require_role("admin")):
    rt = db.query(RoomType).filter(RoomType.id == tid).first()
    if not rt: raise HTTPException(status_code=404, detail="房型不存在")
    rt.is_active = False; db.commit()
    return {"message": "房型已禁用"}
