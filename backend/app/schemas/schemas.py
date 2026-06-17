from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: int
    username: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: str
    is_active: bool
    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    password: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: str = "receptionist"

class RoomTypeOut(BaseModel):
    id: int
    name: str
    base_price: Decimal
    area: Optional[int] = None
    bed_type: Optional[str] = None
    capacity: int
    amenities: Optional[str] = None
    description: Optional[str] = None
    is_active: bool
    class Config:
        from_attributes = True

class RoomTypeCreate(BaseModel):
    name: str
    base_price: Decimal
    area: Optional[int] = None
    bed_type: Optional[str] = None
    capacity: int = 2
    amenities: Optional[str] = None
    description: Optional[str] = None

class RoomOut(BaseModel):
    id: int
    room_no: str
    room_type_id: int
    floor: Optional[str] = None
    status: str
    remark: Optional[str] = None
    created_at: datetime
    room_type: Optional[RoomTypeOut] = None
    class Config:
        from_attributes = True

class RoomCreate(BaseModel):
    room_no: str
    room_type_id: int
    floor: Optional[str] = None
    remark: Optional[str] = None

class GuestOut(BaseModel):
    id: int
    name: str
    phone: Optional[str] = None
    id_card: Optional[str] = None
    member_level: str
    created_at: datetime
    class Config:
        from_attributes = True

class GuestCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    id_card: Optional[str] = None
    member_level: str = "normal"

class ReservationOut(BaseModel):
    id: int
    reservation_no: str
    guest_id: int
    room_id: int
    check_in_date: date
    check_out_date: date
    nights: int
    total_amount: Decimal
    status: str
    source: str
    remark: Optional[str] = None
    created_at: datetime
    guest: Optional[GuestOut] = None
    room: Optional[RoomOut] = None
    class Config:
        from_attributes = True

class ReservationCreate(BaseModel):
    guest_id: int
    room_id: int
    check_in_date: date
    check_out_date: date
    nights: int = 1
    total_amount: Decimal = Decimal("0")
    source: str = "walkin"
    remark: Optional[str] = None

class ReservationConfirm(BaseModel):
    pass

class CheckInOut(BaseModel):
    id: int
    reservation_id: Optional[int] = None
    guest_id: int
    room_id: int
    check_in_time: datetime
    check_out_time: Optional[datetime] = None
    deposit: Decimal
    status: str
    created_at: datetime
    guest: Optional[GuestOut] = None
    room: Optional[RoomOut] = None
    class Config:
        from_attributes = True

class CheckInCreate(BaseModel):
    reservation_id: Optional[int] = None
    guest_id: int
    room_id: int
    deposit: Decimal = Decimal("0")

class CheckOutData(BaseModel):
    pass

class ChargeOut(BaseModel):
    id: int
    check_in_id: int
    item_name: str
    quantity: int
    unit_price: Decimal
    amount: Decimal
    charge_time: datetime
    remark: Optional[str] = None
    class Config:
        from_attributes = True

class ChargeCreate(BaseModel):
    check_in_id: int
    item_name: str
    quantity: int = 1
    unit_price: Decimal = Decimal("0")
    remark: Optional[str] = None

class PaymentOut(BaseModel):
    id: int
    check_in_id: int
    amount: Decimal
    payment_method: str
    pay_time: datetime
    remark: Optional[str] = None
    class Config:
        from_attributes = True

class PaymentCreate(BaseModel):
    check_in_id: int
    amount: Decimal
    payment_method: str = "cash"
    remark: Optional[str] = None

class DashboardStats(BaseModel):
    total_rooms: int
    available_rooms: int
    occupied_rooms: int
    cleaning_rooms: int
    maintenance_rooms: int
    today_checkins: int
    today_checkouts: int
    pending_reservations: int
    today_revenue: Decimal

class RoomStatusItem(BaseModel):
    room_id: int
    room_no: str
    floor: Optional[str] = None
    status: str
    room_type_name: Optional[str] = None

class DashboardOut(BaseModel):
    stats: DashboardStats
    room_status: List[RoomStatusItem]
    recent_reservations: List[ReservationOut]
    today_payments: List[PaymentOut]

class CleaningTaskOut(BaseModel):
    id: int
    task_no: str
    room_id: int
    check_in_id: Optional[int] = None
    housekeeper_id: Optional[int] = None
    dirt_level: str
    status: str
    priority: int
    estimated_minutes: int
    assigned_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    deadline: Optional[datetime] = None
    accepted_at: Optional[datetime] = None
    accept_result: Optional[str] = None
    reject_reason: Optional[str] = None
    remark: Optional[str] = None
    created_at: datetime
    is_overdue: Optional[bool] = False
    room: Optional[RoomOut] = None
    housekeeper: Optional[UserOut] = None
    class Config:
        from_attributes = True

class CleaningTaskCreate(BaseModel):
    room_id: int
    check_in_id: Optional[int] = None
    dirt_level: str = "medium"
    priority: int = 5
    estimated_minutes: int = 60
    remark: Optional[str] = None

class CleaningTaskAssign(BaseModel):
    housekeeper_id: int
    deadline: Optional[datetime] = None
    remark: Optional[str] = None

class CleaningTaskStart(BaseModel):
    pass

class CleaningTaskComplete(BaseModel):
    remark: Optional[str] = None

class CleaningTaskAccept(BaseModel):
    accept_result: str
    reject_reason: Optional[str] = None

class HousekeeperOut(BaseModel):
    id: int
    username: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    class Config:
        from_attributes = True

class HousekeeperWorkload(BaseModel):
    housekeeper: HousekeeperOut
    pending_count: int = 0
    in_progress_count: int = 0
    total_today: int = 0
