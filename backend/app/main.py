import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'deps'))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.routers import auth, users, room_types, rooms, guests, reservations, check_ins, charges, payments, dashboard, cleaning_tasks

Base.metadata.create_all(bind=engine)

app = FastAPI(title="酒店管理系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(room_types.router, prefix="/api/room-types", tags=["房型"])
app.include_router(rooms.router, prefix="/api/rooms", tags=["房间"])
app.include_router(guests.router, prefix="/api/guests", tags=["客户"])
app.include_router(reservations.router, prefix="/api/reservations", tags=["预订"])
app.include_router(check_ins.router, prefix="/api/check-ins", tags=["入住"])
app.include_router(charges.router, prefix="/api/charges", tags=["消费"])
app.include_router(payments.router, prefix="/api/payments", tags=["支付"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["看板"])
app.include_router(cleaning_tasks.router, prefix="/api/cleaning-tasks", tags=["保洁任务"])

@app.get("/")
def root():
    return {"message": "酒店管理系统 API"}
