from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import Reservation, Room, Guest
from app.schemas.schemas import ReservationOut, ReservationCreate
from app.routers.auth import get_current_user, require_role

router = APIRouter()

def gen_reservation_no(db: Session) -> str:
    now = datetime.now()
    count = db.query(Reservation).filter(Reservation.created_at >= now.replace(hour=0, minute=0, second=0)).count()
    return f"R{now.strftime('%Y%m%d')}{str(count+1).zfill(4)}"

@router.get("", response_model=List[ReservationOut])
def list_reservations(status: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(Reservation).order_by(Reservation.created_at.desc())
    if status: q = q.filter(Reservation.status == status)
    return q.all()

@router.post("", response_model=ReservationOut)
def create_reservation(data: ReservationCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    room = db.query(Room).filter(Room.id == data.room_id).first()
    if not room: raise HTTPException(status_code=400, detail="房间不存在")
    # Calculate nights
    nights = (data.check_out_date - data.check_in_date).days
    if nights <= 0: raise HTTPException(status_code=400, detail="离店日期必须晚于入住日期")
    # Calculate total amount from room type base price
    total = data.total_amount
    if total == 0 and room.room_type:
        total = room.room_type.base_price * nights
    r = Reservation(
        reservation_no=gen_reservation_no(db),
        guest_id=data.guest_id,
        room_id=data.room_id,
        check_in_date=data.check_in_date,
        check_out_date=data.check_out_date,
        nights=nights,
        total_amount=total,
        source=data.source,
        remark=data.remark
    )
    db.add(r); db.commit(); db.refresh(r); return r

@router.post("/{rid}/confirm")
def confirm_reservation(rid: int, db: Session = Depends(get_db), _=require_role("admin", "manager", "receptionist")):
    r = db.query(Reservation).filter(Reservation.id == rid).first()
    if not r: raise HTTPException(status_code=404, detail="预订不存在")
    if r.status != "pending": raise HTTPException(status_code=400, detail="只能确认待确认预订")
    r.status = "confirmed"
    db.commit(); return {"message": "预订已确认"}

@router.post("/{rid}/cancel")
def cancel_reservation(rid: int, db: Session = Depends(get_db), _=require_role("admin", "manager", "receptionist")):
    r = db.query(Reservation).filter(Reservation.id == rid).first()
    if not r: raise HTTPException(status_code=404, detail="预订不存在")
    if r.status in ["checked_in", "completed"]:
        raise HTTPException(status_code=400, detail="已入住的预订不能取消")
    r.status = "cancelled"
    db.commit(); return {"message": "预订已取消"}
