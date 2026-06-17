from sqlalchemy import Column, Integer, String, DateTime, Date, Numeric, ForeignKey, Text, Boolean, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50))
    phone = Column(String(20))
    role = Column(String(20), default='receptionist')
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)

class RoomType(Base):
    __tablename__ = 'room_types'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    base_price = Column(Numeric(10, 2), nullable=False)
    area = Column(Integer)
    bed_type = Column(String(20))
    capacity = Column(Integer, default=2)
    amenities = Column(String(255))
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    rooms = relationship('Room', back_populates='room_type')

class Room(Base):
    __tablename__ = 'rooms'
    id = Column(Integer, primary_key=True, index=True)
    room_no = Column(String(20), unique=True, nullable=False)
    room_type_id = Column(Integer, ForeignKey('room_types.id'))
    floor = Column(String(10))
    status = Column(String(20), default='available')
    remark = Column(String(255))
    created_at = Column(DateTime, default=datetime.now)
    room_type = relationship('RoomType', back_populates='rooms')

class Guest(Base):
    __tablename__ = 'guests'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    phone = Column(String(20))
    id_card = Column(String(18))
    member_level = Column(String(20), default='normal')
    created_at = Column(DateTime, default=datetime.now)

class Reservation(Base):
    __tablename__ = 'reservations'
    id = Column(Integer, primary_key=True, index=True)
    reservation_no = Column(String(32), unique=True, nullable=False)
    guest_id = Column(Integer, ForeignKey('guests.id'))
    room_id = Column(Integer, ForeignKey('rooms.id'))
    check_in_date = Column(Date, nullable=False)
    check_out_date = Column(Date, nullable=False)
    nights = Column(Integer, default=1)
    total_amount = Column(Numeric(10, 2), default=0)
    status = Column(String(20), default='pending')
    source = Column(String(20), default='walkin')
    remark = Column(String(255))
    created_at = Column(DateTime, default=datetime.now)
    guest = relationship('Guest')
    room = relationship('Room')

class CheckIn(Base):
    __tablename__ = 'check_ins'
    id = Column(Integer, primary_key=True, index=True)
    reservation_id = Column(Integer, ForeignKey('reservations.id'), nullable=True)
    guest_id = Column(Integer, ForeignKey('guests.id'))
    room_id = Column(Integer, ForeignKey('rooms.id'))
    check_in_time = Column(DateTime, default=datetime.now)
    check_out_time = Column(DateTime)
    deposit = Column(Numeric(10, 2), default=0)
    status = Column(String(20), default='active')
    created_at = Column(DateTime, default=datetime.now)
    guest = relationship('Guest')
    room = relationship('Room')
    reservation = relationship('Reservation')

class Charge(Base):
    __tablename__ = 'charges'
    id = Column(Integer, primary_key=True, index=True)
    check_in_id = Column(Integer, ForeignKey('check_ins.id'))
    item_name = Column(String(50), nullable=False)
    quantity = Column(Integer, default=1)
    unit_price = Column(Numeric(10, 2), default=0)
    amount = Column(Numeric(10, 2), default=0)
    charge_time = Column(DateTime, default=datetime.now)
    remark = Column(String(255))

class Payment(Base):
    __tablename__ = 'payments'
    id = Column(Integer, primary_key=True, index=True)
    check_in_id = Column(Integer, ForeignKey('check_ins.id'))
    amount = Column(Numeric(10, 2), nullable=False)
    payment_method = Column(String(20), default='cash')
    pay_time = Column(DateTime, default=datetime.now)
    remark = Column(String(255))

class CleaningTask(Base):
    __tablename__ = 'cleaning_tasks'
    id = Column(Integer, primary_key=True, index=True)
    task_no = Column(String(32), unique=True, nullable=False)
    room_id = Column(Integer, ForeignKey('rooms.id'), nullable=False)
    check_in_id = Column(Integer, ForeignKey('check_ins.id'))
    housekeeper_id = Column(Integer, ForeignKey('users.id'))
    dirt_level = Column(String(20), default='medium')
    status = Column(String(20), default='pending')
    priority = Column(Integer, default=5)
    estimated_minutes = Column(Integer, default=60)
    assigned_at = Column(DateTime)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    deadline = Column(DateTime)
    accepted_at = Column(DateTime)
    accept_result = Column(String(20))
    reject_reason = Column(String(255))
    remark = Column(String(255))
    created_at = Column(DateTime, default=datetime.now)
    room = relationship('Room')
    check_in = relationship('CheckIn')
    housekeeper = relationship('User', foreign_keys=[housekeeper_id])
