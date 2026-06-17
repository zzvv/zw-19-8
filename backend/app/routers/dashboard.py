from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, date
from sqlalchemy import func
from app.core.database import get_db
from app.models.models import Room, Reservation, CheckIn, Payment
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("")
def dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    total_rooms = db.query(Room).count()
    available = db.query(Room).filter(Room.status == "available").count()
    occupied = db.query(Room).filter(Room.status == "occupied").count()
    cleaning = db.query(Room).filter(Room.status == "cleaning").count()
    maintenance = db.query(Room).filter(Room.status == "maintenance").count()

    today = date.today()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    today_checkins = db.query(CheckIn).filter(
        CheckIn.check_in_time >= today_start,
        CheckIn.check_in_time <= today_end
    ).count()

    today_checkouts = db.query(CheckIn).filter(
        CheckIn.check_out_time >= today_start,
        CheckIn.check_out_time <= today_end,
        CheckIn.status == "completed"
    ).count()

    pending_reservations = db.query(Reservation).filter(Reservation.status == "pending").count()

    today_revenue = db.query(func.coalesce(func.sum(Payment.amount), 0)).filter(
        Payment.pay_time >= today_start,
        Payment.pay_time <= today_end
    ).scalar()

    room_status = []
    for r in db.query(Room).order_by(Room.floor, Room.room_no).all():
        room_status.append({
            "room_id": r.id,
            "room_no": r.room_no,
            "floor": r.floor,
            "status": r.status,
            "room_type_name": r.room_type.name if r.room_type else None
        })

    recent_reservations = db.query(Reservation).order_by(Reservation.created_at.desc()).limit(5).all()
    today_payments = db.query(Payment).filter(Payment.pay_time >= today_start).order_by(Payment.pay_time.desc()).limit(5).all()

    return {
        "stats": {
            "total_rooms": total_rooms,
            "available_rooms": available,
            "occupied_rooms": occupied,
            "cleaning_rooms": cleaning,
            "maintenance_rooms": maintenance,
            "today_checkins": today_checkins,
            "today_checkouts": today_checkouts,
            "pending_reservations": pending_reservations,
            "today_revenue": float(today_revenue or 0),
        },
        "room_status": room_status,
        "recent_reservations": recent_reservations,
        "today_payments": today_payments,
    }
