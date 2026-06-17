from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Room, RoomType
from app.schemas.schemas import RoomOut, RoomCreate
from app.routers.auth import get_current_user, require_role
from app.core.cleaning_service import can_room_be_available, get_room_pending_task

router = APIRouter()

@router.get("", response_model=List[RoomOut])
def list_rooms(status: Optional[str] = None, floor: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(Room)
    if status: q = q.filter(Room.status == status)
    if floor: q = q.filter(Room.floor == floor)
    return q.order_by(Room.floor, Room.room_no).all()

@router.post("", response_model=RoomOut)
def create_room(data: RoomCreate, db: Session = Depends(get_db), _=require_role("admin", "manager")):
    if db.query(Room).filter(Room.room_no == data.room_no).first():
        raise HTTPException(status_code=400, detail="房间号已存在")
    r = Room(**data.dict())
    db.add(r); db.commit(); db.refresh(r); return r

@router.put("/{rid}", response_model=RoomOut)
def update_room(rid: int, data: RoomCreate, db: Session = Depends(get_db), _=require_role("admin", "manager")):
    r = db.query(Room).filter(Room.id == rid).first()
    if not r: raise HTTPException(status_code=404, detail="房间不存在")
    for k, v in data.dict().items(): setattr(r, k, v)
    db.commit(); db.refresh(r); return r

@router.post("/{rid}/status")
def update_room_status(rid: int, status: str, db: Session = Depends(get_db), _=require_role("admin", "manager", "receptionist")):
    r = db.query(Room).filter(Room.id == rid).first()
    if not r: raise HTTPException(status_code=404, detail="房间不存在")
    
    if status == "available":
        pending_task = get_room_pending_task(db, rid)
        if pending_task:
            raise HTTPException(
                status_code=400,
                detail=f"该房间存在未完成的保洁任务(任务号: {pending_task.task_no})，请先完成保洁验收后再设置为可售状态"
            )
    
    r.status = status
    db.commit()
    return {"message": "状态已更新"}

@router.delete("/{rid}")
def delete_room(rid: int, db: Session = Depends(get_db), _=require_role("admin")):
    r = db.query(Room).filter(Room.id == rid).first()
    if not r: raise HTTPException(status_code=404, detail="房间不存在")
    db.delete(r); db.commit()
    return {"message": "房间已删除"}
