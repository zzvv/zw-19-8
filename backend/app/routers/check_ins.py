from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date
from app.core.database import get_db
from app.models.models import CheckIn, Reservation, Room, Guest
from app.schemas.schemas import CheckInOut, CheckInCreate, CheckOutData
from app.routers.auth import get_current_user, require_role
from app.core.cleaning_service import auto_create_cleaning_task, can_room_be_available

router = APIRouter()

@router.get("", response_model=List[CheckInOut])
def list_check_ins(status: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(CheckIn).order_by(CheckIn.check_in_time.desc())
    if status: q = q.filter(CheckIn.status == status)
    return q.all()

@router.post("", response_model=CheckInOut)
def create_check_in(data: CheckInCreate, db: Session = Depends(get_db), _=require_role("admin", "manager", "receptionist")):
    room = db.query(Room).filter(Room.id == data.room_id).first()
    if not room: raise HTTPException(status_code=400, detail="房间不存在")
    if room.status != "available": raise HTTPException(status_code=400, detail="房间不可用")
    if not can_room_be_available(db, room.id):
        raise HTTPException(status_code=400, detail="该房间存在未完成的保洁任务，无法入住")
    ci = CheckIn(**data.dict())
    room.status = "occupied"
    if data.reservation_id:
        res = db.query(Reservation).filter(Reservation.id == data.reservation_id).first()
        if res: res.status = "checked_in"
    db.add(ci); db.commit(); db.refresh(ci); return ci

@router.post("/{cid}/checkout")
def checkout(cid: int, db: Session = Depends(get_db), _=require_role("admin", "manager", "receptionist")):
    ci = db.query(CheckIn).filter(CheckIn.id == cid).first()
    if not ci: raise HTTPException(status_code=404, detail="入住单不存在")
    if ci.status != "active": raise HTTPException(status_code=400, detail="入住单已结账")
    ci.status = "completed"
    ci.check_out_time = datetime.now()
    if ci.room:
        ci.room.status = "cleaning"
    db.commit()
    
    cleaning_task = auto_create_cleaning_task(db, ci)
    
    return {
        "message": "退房成功",
        "cleaning_task_id": cleaning_task.id if cleaning_task else None,
        "cleaning_task_no": cleaning_task.task_no if cleaning_task else None
    }
